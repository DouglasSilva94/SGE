from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import (
    CustomUser, Aluno, Professor, Responsavel,
    Turma, Disciplina, TurmaDisciplinaProfessor,
    Aula, RegistroFrequencia
)

# Register your models here.

# ----------------------------------------------------
# 1. Configuração do CustomUser no Admin
# ----------------------------------------------------

# Criamos um Admin customizado para o CustomUser
class CustomUserAdmin(BaseUserAdmin):
    # Campos que aparecerão na lista de usuários (list_display)
    list_display = ('id','username', 'email', 'first_name', 'last_name', 'is_staff', 'is_aluno', 'is_professor', 'is_responsavel')
    
    # Campos que podem ser usados para filtrar a lista
    list_filter = ('is_staff', 'is_aluno', 'is_professor', 'is_responsavel')

    # Campos que aparecerão no formulário de edição do usuário
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Perfis e Tipos', {'fields': (
            'is_aluno', 
            'is_professor', 
            'is_responsavel', 
            'is_secretaria', 
            'cpf', 
            'telefone'
        )}),
    )
    # Adicionar os novos campos à lista de campos a serem pesquisados
    search_fields = ('username', 'first_name', 'last_name', 'email', 'cpf')
    
# Desregistra o User padrão e registra o CustomUser
admin.site.register(CustomUser, CustomUserAdmin)


# ----------------------------------------------------
# 2. Registrando os Modelos de Perfil
# ----------------------------------------------------

@admin.register(Aluno)
class AlunoAdmin(admin.ModelAdmin):
    list_display = ('matricula', 'object_id', 'nome_completo', 'turma_atual', 'data_nascimento')
    search_fields = ('matricula', 'user__first_name', 'user__last_name')
    list_filter = ('turma',)

    def object_id(self, obj):
        return obj.pk
    object_id.short_description = 'ID'
    
    # Campo personalizado para mostrar o nome completo na lista
    def nome_completo(self, obj):
        return obj.user.get_full_name()
    nome_completo.short_description = 'Nome Completo'
    
    def turma_atual(self, obj):
        return obj.turma.nome if obj.turma else 'Sem Turma'


@admin.register(Professor)
class ProfessorAdmin(admin.ModelAdmin):
    list_display = ('nome_completo', 'object_id', 'formacao', 'is_coordenador')
    search_fields = ('user__first_name', 'user__last_name', 'formacao')

    def object_id(self, obj):
        return obj.pk
    object_id.short_description = 'ID'
    
    def nome_completo(self, obj):
        return obj.user.get_full_name()
    nome_completo.short_description = 'Nome Completo'

@admin.register(Responsavel)
class ResponsavelAdmin(admin.ModelAdmin):
    list_display = ('nome_completo', 'object_id', 'grau_parentesco', 'is_responsavel_financeiro')
    search_fields = ('user__first_name', 'user__last_name', 'grau_parentesco')
    filter_horizontal = ('alunos',) # Interface amigável para selecionar vários alunos

    def object_id(self, obj):
        return obj.pk
    object_id.short_description = 'ID'

    def nome_completo(self, obj):
        return obj.user.get_full_name()
    nome_completo.short_description = 'Nome Completo'


# ----------------------------------------------------
# 3. Registrando os Modelos de Estrutura
# ----------------------------------------------------

@admin.register(Turma)
class TurmaAdmin(admin.ModelAdmin):
    list_display = ('id','nome', 'ano_letivo', 'capacidade', 'contagem_alunos')
    search_fields = ('nome', 'ano_letivo')
    
    # Adiciona a contagem de alunos na lista
    def contagem_alunos(self, obj):
        return obj.alunos.count()

@admin.register(Disciplina)
class DisciplinaAdmin(admin.ModelAdmin):
    list_display = ('id','nome', 'codigo')
    search_fields = ('nome', 'codigo')


@admin.register(TurmaDisciplinaProfessor)
class TdpAdmin(admin.ModelAdmin):
    list_display = ('id','turma', 'disciplina', 'professor')
    list_filter = ('turma', 'disciplina', 'professor')
    search_fields = ('turma__nome', 'disciplina__nome', 'professor__user__first_name')

# ----------------------------------------------------
# 4. Registrando os Modelos de Frequência
# ----------------------------------------------------

# Inline para Registro de Frequência
# Permite que, ao cadastrar uma Aula, você já cadastre a frequência de todos os alunos.
class RegistroFrequenciaInline(admin.TabularInline):
    model = RegistroFrequencia
    extra = 1 # Número de formulários extras para facilitar o cadastro
    fields = ('aluno', 'presente', 'justificativa')
    
    # Restringe a escolha do aluno apenas aos alunos daquela turma
    # OBS: Para funcionar perfeitamente, o Admin precisa de um queryset customizado,
    # mas o básico é útil para começar.

@admin.register(Aula)
class AulaAdmin(admin.ModelAdmin):
    list_display = ('id','turma_disciplina_professor', 'data', 'conteudo_ministrado')
    list_filter = ('data', 'turma_disciplina_professor__turma', 'turma_disciplina_professor__disciplina')
    search_fields = ('turma_disciplina_professor__turma__nome', 'conteudo_ministrado')
    date_hierarchy = 'data'
    
    # Usa o inline para que o Registro de Frequência apareça junto com o cadastro da Aula
    inlines = [RegistroFrequenciaInline]

@admin.register(RegistroFrequencia)
class RegistroFrequenciaAdmin(admin.ModelAdmin):
    list_display = ('id','aluno', 'aula', 'presente', 'justificativa')
    list_filter = ('presente', 'aula__data', 'aula__turma_disciplina_professor__disciplina')
    search_fields = ('aluno__user__first_name', 'aula__turma_disciplina_professor__disciplina__nome')