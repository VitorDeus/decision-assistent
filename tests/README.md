# 🧪 Estrutura de Testes - Clean Code Architecture

## 📁 Organização de Diretórios

```
tests/
├── conftest.py                    # Fixtures COMPARTILHADAS (unit + integration)
├── pytest.ini                     # Configuração centralizada do pytest
├── fixtures/                      # Dados de teste reutilizáveis
│   ├── __init__.py
│   └── mock_responses.py          # Respostas mockadas dos assistentes
├── unit/                          # Testes unitários (isolam componentes)
│   ├── __init__.py
│   ├── conftest.py               # Fixtures específicas de unit tests
│   ├── test_chain_app.py         # Testes da classe ChainApp
│   ├── test_graph_app.py         # Testes da classe GraphApp
│   └── test_chatbot.py           # Testes da classe ChatBot
└── integration/                   # Testes de integração (fluxos completos)
    ├── __init__.py
    ├── conftest.py               # Fixtures específicas de integration tests
    └── test_workflow.py          # Testes end-to-end
```

## 🎯 Responsabilidade de Cada Arquivo

### `tests/conftest.py` - Fixtures Compartilhadas Globalmente
**O que contém:**
- `mock_env_vars`: Variáveis de ambiente para toda suite

**Por quê essa estrutura:**
- Fixtures usadas por TODOS os testes ficam no nível global
- Reduz duplicação entre unit e integration
- Mais fácil de manter

### `tests/fixtures/mock_responses.py` - Dados de Teste
**O que contém:**
- Respostas mockadas dos 3 assistentes
- Funções helpers para criar mock messages
- Cenários realistas (carreira, estresse, negócio, pessoal)

**Por quê essa estrutura:**
- Dados reutilizáveis não são "fixtures do pytest", são módulos importáveis
- Pode ser usado por qualquer teste
- Fácil de ler, atualizar e estender

### `tests/unit/conftest.py` - Fixtures de Unit Tests
**O que contém:**
- `mock_llm`: Mock de ChatGroq isolado
- `mock_chatgroq_class`: Monkeypatch de ChatGroq
- `mock_stategraph_class`: Monkeypatch de StateGraph
- `mock_graph_response`: Resposta completa do grafo
- `mock_empty_graph_response`: Resposta vazia (edge case)

**Por quê essa estrutura:**
- Fixtures de mocking isoladas de testes de integração
- Unit tests precisam mockar TUDO (LLM, StateGraph, MemorySaver)
- Evita "fixture pollution" do integration tests

### `tests/integration/conftest.py` - Fixtures de Integration Tests
**O que contém:**
- `mock_complete_workflow`: Workflow multi-turno com memória
- `mock_three_assistant_flow`: Fluxo dos 3 assistentes
- Fixtures de cenários (carreira, estresse, negócio, pessoal)
- `workflow_validator`: Validador de sequência de fluxos
- `conversation_tracker`: Rastreador de conversas multi-turno

**Por quê essa estrutura:**
- Integration tests precisam de mocks mas focam no FLUXO, não em componentes
- Fixtures para validar workflows completos
- Separa concerns de unit vs integration

## 🔄 Herança de Fixtures (Pytest Scope Resolution)

Quando um teste roda, pytest procura fixtures nesta ordem:

1. **Escopo local** (arquivo do teste) → Nada aqui
2. **Escopo de package** (conftest.py na pasta) → `tests/unit/conftest.py` ou `tests/integration/conftest.py`
3. **Escopo raiz** (conftest.py na raiz) → `tests/conftest.py`

**Exemplo:**
```python
# tests/unit/test_chain_app.py
def test_something(mock_env_vars, mock_llm):
    # mock_env_vars vem de tests/conftest.py (global)
    # mock_llm vem de tests/unit/conftest.py (local)
    pass
```

## 🧪 Rodando Testes

### Rodar TODOS os testes
```bash
poetry run pytest
```

### Rodar APENAS testes unitários
```bash
poetry run pytest -m unit
# ou
poetry run pytest tests/unit/
```

### Rodar APENAS testes de integração
```bash
poetry run pytest -m integration
# ou
poetry run pytest tests/integration/
```

### Rodar APENAS testes da classe ChainApp
```bash
poetry run pytest tests/unit/test_chain_app.py -v
```

### Com cobertura de código
```bash
poetry run pytest --cov=src --cov-report=html
# Abre: htmlcov/index.html
```

### Rodar testes em paralelo (rápido)
```bash
poetry run pytest -n auto
# Requer: pip install pytest-xdist
```

## 📊 Estatísticas da Suite

| Tipo | Arquivo | Testes | Propósito |
|------|---------|--------|-----------|
| **Unit** | test_chain_app.py | 23 | ChainApp isolado |
| **Unit** | test_graph_app.py | 35 | GraphApp isolado |
| **Unit** | test_chatbot.py | 25 | ChatBot isolado |
| **Integration** | test_workflow.py | 30 | Workflows completos |
| **TOTAL** | - | **113** | Cobertura completa |

## 🎓 Princípios de Design

### 1. **Separation of Concerns**
- Fixtures compartilhadas (global)
- Fixtures específicas (locais)
- Dados de teste (fixtures/ module)

### 2. **DRY (Don't Repeat Yourself)**
- `mock_env_vars` usado por 100+ testes
- Respostas mockadas em `fixtures/mock_responses.py`
- Cenários reutilizáveis

### 3. **Single Responsibility**
- Cada conftest.py tem responsabilidade clara
- Cada módulo em fixtures/ tem propósito específico
- Testes focados em seu escopo (unit vs integration)

### 4. **Open/Closed Principle**
- Fácil ADICIONAR novos testes
- Difícil QUEBRAR testes existentes
- Estrutura extensível para novos cenários

## 🔧 Adicionando Novos Testes

### Adicionar novo unit test
```python
# tests/unit/test_novo_componente.py
import pytest
from main import NovoComponente

class TestNovoComponente:
    def test_algo(self, mock_env_vars, mock_llm):
        # Automáticamente marcado com @pytest.mark.unit
        app = NovoComponente()
        # ... teste aqui
```

### Adicionar novo integration test
```python
# tests/integration/test_novo_workflow.py
import pytest
from main import ChatBot

class TestNovoWorkflow:
    def test_workflow_completo(self, mock_env_vars, mock_complete_workflow):
        # Automáticamente marcado com @pytest.mark.integration
        bot = ChatBot()
        # ... teste de fluxo aqui
```

### Adicionar novos dados de teste
```python
# tests/fixtures/mock_responses.py
NEW_SCENARIO = {
    "question": "Nova pergunta?",
    "optimus": "Resposta do Optimus",
    "bumblebee": "Resposta do Bumblebee",
    "ratchet": "Resposta do Ratchet",
}
```

Depois use em `conftest.py`:
```python
@pytest.fixture
def scenario_novo():
    return {
        "question": NEW_SCENARIO["question"],
        "mock_responses": NEW_SCENARIO,
    }
```

## ✅ Checklist: Clean Code & Best Practices

- ✅ Fixtures em níveis apropriados (global, package, local)
- ✅ Mocks isolados por tipo de teste (unit vs integration)
- ✅ Dados de teste em módulo separado (fixtures/)
- ✅ Configuração centralizada (pytest.ini)
- ✅ Documentação clara em cada conftest.py
- ✅ Separação de concerns (responsabilidade única)
- ✅ Fácil descoberta de testes (pytest auto-discovery)
- ✅ Marcadores customizados (@pytest.mark.unit, .integration)
- ✅ Sem duplicação de código (DRY)
- ✅ Extensível para novos testes

## 📚 Referências

- [Pytest Best Practices](https://docs.pytest.org/en/stable/how-to_configure.html)
- [Fixture Scopes](https://docs.pytest.org/en/stable/fixture.html#scope-sharing-fixtures-across-classes-modules-packages-and-sessions)
- [Clean Code Testing](https://msmvps.com/blogs/nettymore/archive/2015/10/10/testing-best-practices.aspx)
