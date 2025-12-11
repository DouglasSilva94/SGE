# core/serializers.py
from rest_framework import serializers
from .models import CustomUser, Turma, Professor, Disciplina

# Serializer para o usuário base
class CustomUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        # Incluímos apenas os campos essenciais para visualização
        fields = ('id', 'first_name', 'last_name', 'email', 'is_aluno', 'is_professor', 'is_responsavel')

# Serializer para o Professor (inclui os dados do usuário)
class ProfessorSerializer(serializers.ModelSerializer):
    # Usa o CustomUserSerializer para exibir os detalhes do usuário
    user = CustomUserSerializer() 
    
    class Meta:
        model = Professor
        fields = ('user', 'formacao', 'is_coordenador')

# Serializer para Disciplina
class DisciplinaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Disciplina
        fields = ('id', 'nome', 'codigo')

# Serializer para Turma (incluindo o ano letivo)
class TurmaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Turma
        fields = ('id', 'nome', 'ano_letivo')

from .models import TurmaDisciplinaProfessor, Aluno, Aula, RegistroFrequencia

# Serializer para listar a alocação do professor
class TurmaDisciplinaProfessorSerializer(serializers.ModelSerializer):
    turma_nome = serializers.CharField(source='turma.nome', read_only=True)
    disciplina_nome = serializers.CharField(source='disciplina.nome', read_only=True)
    
    class Meta:
        model = TurmaDisciplinaProfessor
        fields = ('id', 'turma_nome', 'disciplina_nome', 'turma_id', 'disciplina_id', 'professor_id')

# ----------------------------------------------------
# Serializers para Frequência
# ----------------------------------------------------

# Serializer para listar Alunos (visão simplificada para a lista de frequência)
class AlunoFrequenciaSerializer(serializers.ModelSerializer):
    nome_completo = serializers.CharField(source='user.get_full_name', read_only=True)
    
    class Meta:
        model = Aluno
        fields = ('matricula', 'nome_completo', 'user_id')
        read_only_fields = fields # Apenas leitura aqui

# Serializer para o Registro de Frequência (usado para receber dados do professor)
class RegistroFrequenciaCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = RegistroFrequencia
        # Receberemos o aluno, a aula e se ele estava presente/ausente
        fields = ('aluno', 'presente', 'justificativa')

# Serializer principal para Lançamento de Aula (recebe o POST com a aula e os registros)
class AulaCreateSerializer(serializers.ModelSerializer):
    # Permite receber múltiplos registros de frequência na mesma requisição
    registros = RegistroFrequenciaCreateSerializer(many=True) 

    class Meta:
        model = Aula
        fields = ('turma_disciplina_professor', 'data', 'conteudo_ministrado', 'aulas_previstas', 'registros')

    # Método para salvar a Aula e todos os Registros de Frequência em uma transação
    def create(self, validated_data):
        registros_data = validated_data.pop('registros')
        
        # 1. Cria a instância da Aula
        aula = Aula.objects.create(**validated_data)
        
        # 2. Cria os Registros de Frequência associados
        for registro_data in registros_data:
            RegistroFrequencia.objects.create(aula=aula, **registro_data)
        
        return aula