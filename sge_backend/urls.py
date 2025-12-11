"""
URL configuration for sge_backend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path

# sge_backend/urls.py
from django.contrib import admin
from django.urls import path, include
from rest_framework import routers
from core import views # Importa o views.py do seu app core

# Cria um router para registrar os ViewSets automaticamente
router = routers.DefaultRouter()
router.register(r'turmas', views.TurmaViewSet)
router = routers.DefaultRouter()

# Registra as rotas da Estrutura Acadêmica
router.register(r'turmas', views.TurmaViewSet)
router.register(r'professores', views.ProfessorViewSet)
router.register(r'disciplinas', views.DisciplinaViewSet)

urlpatterns = [
    # URL para o painel de administração
    path("admin/", admin.site.urls),

    # URL base da sua API (ex: http://127.0.0.1:8000/api/)
    path('api/', include(router.urls)),
    
    # NOVAS ROTAS PARA O DIÁRIO DO PROFESSOR
    path('api/diario/turmas_disciplinas/', views.DiarioProfessorViewSet.as_view({'get': 'turmas_disciplinas'}), name='diario-turmas'),
    path('api/diario/alunos_por_turma/<int:turma_id>/', views.DiarioProfessorViewSet.as_view({'get': 'alunos_por_turma'}), name='diario-alunos'),
    path('api/diario/lancar_frequencia/', views.DiarioProfessorViewSet.as_view({'post': 'lancar_frequencia'}), name='diario-lancar'),
]
