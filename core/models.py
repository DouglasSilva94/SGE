from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.

# ----------------------------------------------------
# 1. MODELO DE USUÁRIO CUSTOMIZADO (Extremamente Importante!)
# ----------------------------------------------------

class CustomUser(AbstractUser):
    """
    Modelo de Usuário base para todos os acessos (Aluno, Professor, Pais, Secretário).
    Permite adicionar campos de perfil.
    """
    # Adicionamos campos para definir o tipo de usuário
    is_aluno = models.BooleanField(default=False)
    is_professor = models.BooleanField(default=False)
    is_responsavel = models.BooleanField(default=False)
    is_secretaria = models.BooleanField(default=False)
    
    # Campo para CPF/Identificação
    cpf = models.CharField(
        max_length=11, 
        unique=True, 
        null=True, 
        blank=True, 
        verbose_name="CPF/Identificação"
    )
    
    # Opcional: Telefone (usaremos o AbstractUser para nome, email e senha)
    telefone = models.CharField(max_length=15, null=True, blank=True)

    def __str__(self):
        return self.email or self.username
        
# ----------------------------------------------------
# 2. MODELOS DE PERFIL (Dados específicos de cada tipo)
# ----------------------------------------------------

class Aluno(models.Model):
    """
    Dados específicos do aluno (ligado a um CustomUser).
    """
    user = models.OneToOneField(
        CustomUser, 
        on_delete=models.CASCADE, 
        primary_key=True,
        limit_choices_to={'is_aluno': True} # Garante que só usuários com perfil de aluno sejam ligados aqui
    )
    matricula = models.CharField(max_length=20, unique=True, verbose_name="Número de Matrícula")
    data_nascimento = models.DateField()
    
    # Foreign Keys para a estrutura acadêmica
    turma = models.ForeignKey('Turma', on_delete=models.SET_NULL, null=True, blank=True, related_name='alunos')
    
    def __str__(self):
        return f"{self.user.first_name} ({self.matricula})"

class Responsavel(models.Model):
    """
    Dados específicos do responsável (ligado a um CustomUser)
    e relacionamento com os alunos que ele representa.
    """
    user = models.OneToOneField(
        CustomUser, 
        on_delete=models.CASCADE, 
        primary_key=True,
        limit_choices_to={'is_responsavel': True}
    )
    # Relacionamento M:N (Muitos para Muitos) com Alunos
    alunos = models.ManyToManyField(Aluno, related_name='responsaveis')
    
    is_responsavel_financeiro = models.BooleanField(default=True)
    grau_parentesco = models.CharField(max_length=50, verbose_name="Grau de Parentesco")

    def __str__(self):
        return self.user.get_full_name() or self.user.username
    
class Professor(models.Model):
    """
    Dados específicos do professor.
    """
    user = models.OneToOneField(
        CustomUser,
        on_delete=models.CASCADE,
        primary_key=True,
        limit_choices_to={'is_professor': True}
    )
    # Adicionar campo para especialização ou formação
    formacao = models.CharField(max_length=100, null=True, blank=True)
    
    # Campo para registrar o professor como Coordenador (opcional)
    is_coordenador = models.BooleanField(default=False)

    def __str__(self):
        return self.user.get_full_name() or self.user.username
    
class Disciplina(models.Model):
    """
    Cadastro de todas as disciplinas lecionadas na escola.
    """
    nome = models.CharField(max_length=100, unique=True)
    codigo = models.CharField(max_length=10, unique=True)
    
    def __str__(self):
        return self.nome

class Turma(models.Model):
    """
    Representa uma turma no ano letivo (ex: '7º Ano A - 2025').
    """
    nome = models.CharField(max_length=100) # Ex: 7º Ano A
    ano_letivo = models.IntegerField()
    capacidade = models.IntegerField(default=30)
    
    # Relacionamento de Turma com Professores e Disciplinas
    # Cria uma tabela intermediária para dizer qual professor ensina qual disciplina
    # em qual turma.
    professores = models.ManyToManyField(
        Professor,
        through='TurmaDisciplinaProfessor', # Usaremos um modelo customizado para ligar 3 modelos
        related_name='turmas_lecionadas'
    )
    
    def __str__(self):
        return f"{self.nome} - {self.ano_letivo}"

class TurmaDisciplinaProfessor(models.Model):
    """
    Modelo intermediário para a relação N:N:N: Qual Professor ensina qual Disciplina em qual Turma.
    """
    turma = models.ForeignKey(Turma, on_delete=models.CASCADE)
    disciplina = models.ForeignKey(Disciplina, on_delete=models.CASCADE)
    professor = models.ForeignKey(Professor, on_delete=models.CASCADE)
    
    class Meta:
        unique_together = ('turma', 'disciplina', 'professor') # Garante que não haja duplicidade
        verbose_name = "Alocação de Professor"
        verbose_name_plural = "Alocações de Professores"

class Aula(models.Model):
    """
    Representa uma ocorrência de aula real (ex: Matemática do dia 10/12/2025).
    """
    turma_disciplina_professor = models.ForeignKey(
        TurmaDisciplinaProfessor,
        on_delete=models.CASCADE,
        verbose_name="Turma, Disciplina e Professor"
    )
    data = models.DateField()
    conteudo_ministrado = models.TextField(null=True, blank=True)
    aulas_previstas = models.IntegerField(default=2, verbose_name="Nº de Aulas Previstas")
    
    class Meta:
        unique_together = ('turma_disciplina_professor', 'data')
        verbose_name = "Aula Lançada"
        verbose_name_plural = "Aulas Lançadas"

    def __str__(self):
        return f"{self.turma_disciplina_professor.disciplina.nome} - {self.data}"
    
class RegistroFrequencia(models.Model):
    """
    Registro individual de presença/falta de um aluno em uma aula.
    """
    aluno = models.ForeignKey(Aluno, on_delete=models.CASCADE)
    aula = models.ForeignKey(Aula, on_delete=models.CASCADE)
    
    # Se True, o aluno estava presente. O padrão é True.
    presente = models.BooleanField(default=True) 
    
    # Campo para justificar faltas
    justificativa = models.CharField(max_length=255, null=True, blank=True)
    
    class Meta:
        unique_together = ('aluno', 'aula') # Um aluno só pode ter 1 registro por aula
        verbose_name = "Registro de Frequência"
        verbose_name_plural = "Registros de Frequência"

    def __str__(self):
        status = "P" if self.presente else "F"
        return f"{self.aluno.user.first_name} ({status}) em {self.aula}"