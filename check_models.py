import requests
import os
from dotenv import load_dotenv
from pathlib import Path

# Carregar variáveis de ambiente
project_dir = Path(__file__).parent
env_file = project_dir / '.env'
load_dotenv(env_file)

api_key = os.getenv('GROQ_API_KEY')
url = 'https://api.groq.com/openai/v1/models'

headers = {
    'Authorization': f'Bearer {api_key}',
    'Content-Type': 'application/json'
}

try:
    response = requests.get(url, headers=headers)
    models = response.json()
    
    print('Modelos disponíveis na Groq:')
    for model in models.get('data', []):
        print(f'  - {model["id"]}')
except Exception as e:
    print(f'Erro: {e}')
