# core/views.py
from rest_framework import viewsets
from .models import Turma, Professor, Disciplina
from .serializers import TurmaSerializer, ProfessorSerializer, DisciplinaSerializer
from django.shortcuts import render

from .serializers import (
    # ... outros serializers
    TurmaDisciplinaProfessorSerializer, # Vamos criar esse serializer simples no passo 3
    AlunoFrequenciaSerializer, 
    AulaCreateSerializer
) 

from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.permissions import AllowAny

# Create your views here.

# ViewSet para Turmas: Permite listar e detalhar turmas
class TurmaViewSet(viewsets.ReadOnlyModelViewSet):
    # ReadOnlyModelViewSet: Apenas leitura (GET), pois o cadastro é feito pela Secretaria no Admin
    queryset = Turma.objects.all().order_by('nome')
    serializer_class = TurmaSerializer

# ViewSet para Professores
class ProfessorViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Professor.objects.all().order_by('user__first_name')
    serializer_class = ProfessorSerializer

# ViewSet para Disciplinas
class DisciplinaViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Disciplina.objects.all().order_by('nome')
    serializer_class = DisciplinaSerializer

# ----------------------------------------------------
# ViewSet do Diário de Classe (Professor)
# ----------------------------------------------------

class DiarioProfessorViewSet(viewsets.GenericViewSet):
    # Permissões: O usuário deve estar autenticado e ser um professor
    permission_classes = [IsAuthenticated] 
    
    # 1. LISTAR TURMAS/DISCIPLINAS DO PROFESSOR
    # Rota: /api/diario/turmas_disciplinas/
    def turmas_disciplinas(self, request):
        # Filtra apenas as alocações (TDP) que o usuário logado (professor) leciona
        alocacoes = TurmaDisciplinaProfessor.objects.filter(
            professor__user=request.user,
            turma__ano_letivo=2025 # Filtro útil para o ano atual, por exemplo
        ).select_related('turma', 'disciplina')
        
        serializer = TurmaDisciplinaProfessorSerializer(alocacoes, many=True)
        return Response(serializer.data)

    # 2. LISTAR ALUNOS DA TURMA PARA LANÇAMENTO DE FREQUÊNCIA
    # Rota: /api/diario/alunos_por_turma/<turma_id>/
    def alunos_por_turma(self, request, turma_id=None):
        if not turma_id:
            return Response({"detail": "ID da turma é obrigatório."}, status=status.HTTP_400_BAD_REQUEST)
            
        alunos = Aluno.objects.filter(turma_id=turma_id).select_related('user')
        serializer = AlunoFrequenciaSerializer(alunos, many=True)
        return Response(serializer.data)

    # 3. LANÇAMENTO DE FREQUÊNCIA (CRIAÇÃO DA AULA E DOS REGISTROS)
    # Rota: /api/diario/lancar_frequencia/ (método POST)
    def lancar_frequencia(self, request):
        serializer = AulaCreateSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({"detail": "Frequência lançada com sucesso."}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)