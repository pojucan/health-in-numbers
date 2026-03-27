import requests
import os

# Verificar conexão com o servidor do DATASUS
try:
    response = requests.get("http://ftp.datasus.gov.br/", timeout=10)
    print(f"Conexão com DATASUS: OK (status {response.status_code})")
except Exception as e:
    print(f"Erro de conexão: {e}")