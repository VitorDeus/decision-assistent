# 🔧 Guia de Configuração - Assistente de Decisões Profissionais

## Sumário
1. [Pré-requisitos](#pré-requisitos)
2. [Instalação](#instalação)
3. [Configuração da API](#configuração-da-api)
4. [Executar a Aplicação](#executar-a-aplicação)
5. [Testes](#testes)
6. [Troubleshooting](#troubleshooting)

---

## Pré-requisitos

### Sistema Operacional
- Windows 10+, macOS 10.14+, ou Linux (Ubuntu 18.04+)
- 2GB RAM mínimo
- Conexão com Internet (para chamar API Groq)

### Software Obrigatório
- **Python 3.14** (ou 3.13+)
  - [Download Python](https://www.python.org/downloads/)
  - Verifique: `python --version`

- **Poetry 2.0+** (gerenciador de dependências)
  - [Instale Poetry](https://python-poetry.org/docs/#installation)
  - Windows: `curl -sSL https://install.python-poetry.org | python -` (no PowerShell)
  - macOS/Linux: `curl -sSL https://install.python-poetry.org | python3 -`
  - Verifique: `poetry --version`

- **Git** (para controle de versão)
  - [Download Git](https://git-scm.com/)
  - Verifique: `git --version`

---

## Instalação

### Passo 1: Clonar o Repositório

```bash
git clone https://github.com/seu-usuario/assistente-decisoes.git
cd assistente-decisoes
```

### Passo 2: Configurar Python com Poetry

```bash
# Verificar versão do Python
python --version
# Esperado: Python 3.14.x ou 3.13.x

# Poetry usa automaticamente a versão correta
# Mas você pode especificar manualmente:
poetry env use python3.14
```

### Passo 3: Instalar Dependências

```bash
# Instala todas as dependências do pyproject.toml
poetry install

# Se precisar atualizar as dependências:
poetry update

# Verificar ambiente criado:
poetry env info
```

### Passo 4: Ativar o Ambiente (Opcional)

```bash
# Ativar shell interativo com ambiente Poetry
poetry shell

# Agora você pode rodar sem "poetry run"
python src/main.py
```

Ou sem ativar, use `poetry run` antes de cada comando:
```bash
poetry run python src/main.py
```

---

## Configuração da API

### Obter Chave Groq (Gratuita)

1. Acesse [console.groq.com](https://console.groq.com/login)
2. **Criar Conta** ou fazer login com Google/GitHub
3. No menu esquerdo, clique em **"API Keys"**
4. Clique no botão **"Create API Key"**
5. **Copie** a chave exibida (começa com `gsk_`)
6. ⚠️ Guarde com segurança (não será exibida novamente)

### Configurar Variável de Ambiente

#### Opção 1: Usando arquivo `.env` (Recomendado)

```bash
# Na raiz do projeto, copie o template:
cp .env.example .env

# Abra o arquivo .env com um editor:
# Windows: notepad .env
# macOS/Linux: nano .env

# Edite a linha:
GROQ_API_KEY=sua_chave_aqui

# Salve e feche
```

Conteúdo esperado de `.env`:
```
GROQ_API_KEY=gsk_Xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

#### Opção 2: Variável de Ambiente do Sistema

**Windows (PowerShell Admin):**
```powershell
$env:GROQ_API_KEY = "sua_chave_aqui"
```

**macOS/Linux (Bash):**
```bash
export GROQ_API_KEY="sua_chave_aqui"
```

### Verificar Configuração

```bash
# Rodar script de verificação
poetry run python check_models.py
```

Esperado:
```
✅ Chave GROQ_API_KEY encontrada
✅ Testando conexão com API...
✅ Modelos disponíveis:
  - llama-3.3-70b-versatile
  - llama-3.1-70b-versatile
  ...
```

---

## Executar a Aplicação

### Modo Simples

```bash
poetry run python src/main.py
```

### Modo Interativo (Ambiente ativado)

```bash
# Ativar ambiente Poetry shell
poetry shell

# Agora execute sem "poetry run"
python src/main.py

# Sair do shell Poetry
exit
```

### Exemplo de Uso

```
🤖 Bem-vindo ao Assistente de Decisões!
Faça perguntas para receber 3 perspectivas diferentes
Digite 'sair' para encerrar

Você: Como posso melhorar a produtividade do meu time?
Processando respostas dos 3 assistentes...

🔷 OPTIMUS (Análise Lógica):
[resposta sobre métricas, KPIs, dados...]

🟡 BUMBLEBEE (Perspectiva Humana):
[resposta sobre bem-estar, motivação, ambiente...]

🟢 RATCHET (Solução Pragmática):
[resposta sobre implementação, ferramentas, passos...]
```

---

## Testes

### Rodar Todos os Testes

```bash
poetry run pytest
```

Esperado:
```
===== 113 passed in 2.45s =====
```

### Rodar Testes Específicos

**Apenas testes unitários:**
```bash
poetry run pytest tests/unit/ -v
```

**Apenas testes de integração:**
```bash
poetry run pytest tests/integration/ -v
```

**Teste específico:**
```bash
poetry run pytest tests/unit/test_chain_app.py::TestChainAppBasic::test_initialization -v
```

### Ver Cobertura de Testes

```bash
# Gerar relatório de cobertura
poetry run pytest --cov=src --cov-report=html --cov-report=term-missing

# Abrir relatório HTML (Windows)
start htmlcov/index.html

# macOS
open htmlcov/index.html

# Linux
xdg-open htmlcov/index.html
```

### Rodar Testes com Marker

```bash
# Apenas testes rápidos (sem API)
poetry run pytest -m "not requires_api" -v

# Apenas testes lentes
poetry run pytest -m slow -v

# Apenas testes unitários com marker
poetry run pytest -m unit -v
```

---

## Troubleshooting

### Erro: "Command 'poetry' not found"

**Solução:**
```bash
# Reinstalar Poetry
curl -sSL https://install.python-poetry.org | python3 -

# Adicionar ao PATH (se necessário)
# Windows: Reinicie o PowerShell após instalação
# macOS/Linux: export PATH="$HOME/.local/bin:$PATH"
```

### Erro: "ModuleNotFoundError: No module named 'langchain'"

**Solução:**
```bash
# Garantir que está no ambiente Poetry
poetry shell

# Ou rodar com poetry
poetry run python src/main.py

# Se ainda falhar, reinstale dependências
poetry install --no-cache
```

### Erro: "GROQ_API_KEY not found"

**Solução:**
```bash
# Verificar se .env existe
ls -la .env  # macOS/Linux
dir .env     # Windows

# Se não existe:
cp .env.example .env

# Editar arquivo:
nano .env    # macOS/Linux
notepad .env # Windows

# Adicionar sua chave do console.groq.com
GROQ_API_KEY=sua_chave_aqui

# Testar
poetry run check_models.py
```

### Erro: "API rate limit exceeded"

**Solução:**
```bash
# A conta gratuita Groq tem limite de requisições
# Aguarde alguns minutos antes de chamar a API novamente
# Para uso pesado, considere plano pago em console.groq.com
```

### Erro: "Pytest not found"

**Solução:**
```bash
# Reinstalar com dev extras
poetry install --with dev
```

### Python 3.14 não funciona em seu sistema?

**Solução:**
```bash
# Use Python 3.13 ou 3.12
poetry env use python3.13

# Ou especifique no pyproject.toml:
# [tool.poetry.dependencies]
# python = "^3.13"
```

### Erro ao rodar testes: "Test session starts but hangs"

**Solução:**
```bash
# Pode estar esperando entrada do Groq
# Verifique sua chave GROQ_API_KEY

# Ou rode apenas testes sem API:
poetry run pytest -m "not requires_api" -v
```

---

## Dicas Avançadas

### Usar um Modelo Diferente do Groq

Edite `src/main.py` linha 37:

```python
class GraphApp:
    def __init__(self, model: str = "llama-3.1-70b-versatile"):  # Altere aqui
```

Modelos disponíveis no Groq:
- `llama-3.3-70b-versatile` (padrão, melhor qualidade)
- `llama-3.1-70b-versatile`
- `mixtral-8x7b-32768`

### Alterar Temperatura (Criatividade)

Edite `src/main.py` linhas 45, 62, 75:

```python
self.llm = ChatGroq(model=model, temperature=1.5, api_key=api_key)
# 0.0 = determinístico (copiar)
# 0.7 = equilibrado (padrão)
# 2.0 = muito criativo
```

### Adicionar Novo Assistente

Edite `src/main.py` método `build_graph()`:

```python
nova_assistente = self.make_assistant_node(
    """Você é NOVA, um assistente ESPECIALIZADO.
    Sua força é [descrição]...
    """
)

builder.add_node("nova", nova_assistente)

# Adicione ao fluxo conforme necessário
builder.add_edge("ratchet", "nova")
builder.add_edge("nova", END)
```

### Executar com Debug

```bash
# Python com modo verbose
poetry run python -v src/main.py

# Pytest com debug
poetry run pytest -vv -s
```

---

## Próximos Passos

1. ✅ Instalar dependências
2. ✅ Configurar API Groq
3. ✅ Rodar a aplicação
4. ✅ Explorar os testes
5. 📖 Ler [ARQUITETURA.md](./ARQUITETURA.md)
6. 🔄 Customizar para seus casos de uso
7. 📤 Fazer deploy

---

## Suporte

Se tiver problemas:
1. Verifique [Troubleshooting](#troubleshooting)
2. Consulte [ARQUITETURA.md](./ARQUITETURA.md)
3. Rode `poetry run pytest -v` para verificar integridade
4. Abra uma issue no GitHub

**Happy coding! 🚀**
