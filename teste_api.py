import re
import requests
import json

# --- 1. Credenciais e Dados de Teste ---
USERNAME = 'ManuelaConceicao'
PASSWORD = '8d9&Cxn#' 
BASE_URL = 'http://127.0.0.1:8000'

# Dados para a API de Lançamento
PAYLOAD_LANCAMENTO = {
    "turma_disciplina_professor": 1, 
    "data": "2025-12-09", 
    "conteudo_ministrado": "Teste de Frequência via script Python v2",
    "aulas_previstas": 2, 
    "registros": [
        {"aluno": 5, "presente": True, "justificativa": None},
        {"aluno": 4, "presente": True, "justificativa": None}
    ]
}

# --- 2. Obter CSRF Token (Necessário para o Header X-CSRFToken) ---
print("Passo 1: Obtendo o CSRF token...")
# Usamos uma sessão temporária para garantir que o token seja definido
temp_session = requests.Session()
response = temp_session.get(f'{BASE_URL}/admin/login/')
CSRF_TOKEN = temp_session.cookies.get('csrftoken')

if not CSRF_TOKEN:
    print("ERRO: Não foi possível obter o CSRF token do cookie.")
    exit()

print(f"Token CSRF obtido: {CSRF_TOKEN}")

# --- 3. Lançamento da Frequência (Usando Autenticação Básica) ---
print("\nPasso 2: Lançando a frequência na API com Basic Auth...")

headers = {
    'X-CSRFToken': CSRF_TOKEN,
    'Content-Type': 'application/json'
}

api_url = f'{BASE_URL}/api/diario/lancar_frequencia/'

# *** AQUI USAMOS A AUTENTICAÇÃO BÁSICA E O CSRF TOKEN ***
response = requests.post(
    api_url, 
    headers=headers, 
    data=json.dumps(PAYLOAD_LANCAMENTO), 
    auth=(USERNAME, PASSWORD)
)

# --- 4. Resultado ---
print("\n--- Resultado da API ---")
print(f"Status HTTP: {response.status_code}")
try:
    print(f"Resposta JSON: {response.json()}")
except json.JSONDecodeError:
    print("Resposta não é JSON ou falhou.")
    print(response.text[:500])