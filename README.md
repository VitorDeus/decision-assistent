# 🤖 Assistente de Decisões Profissionais

Um assistente de IA com **três perspectivas especializadas** para ajudar na tomada de decisões: análise lógica, perspectiva humanista e pragmatismo técnico.

## ✨ Features

- **3 Agentes Especializados**:
  - 🔷 **OPTIMUS**: Análise lógica (dados, ROI, resultados)
  - 🟡 **BUMBLEBEE**: Perspectiva humanista (empatia, bem-estar)
  - 🟢 **RATCHET**: Pragmatismo técnico (viabilidade, riscos)

- **Arquitetura**: Multi-agent com LangGraph StateGraph
- **Memória**: Histórico persistido com MemorySaver
- **CLI**: Interface interativa com Rich
- **API**: Groq (llama-3.3-70b) - Gratuito
- **Testes**: 113 testes automáticos com pytest

## 🚀 Quick Start

### Pré-requisitos
- Python 3.14+
- Poetry
- Chave Groq (gratuita em [console.groq.com](https://console.groq.com))

### Instalação

```bash
# Instale dependências
poetry install

# Configure a chave Groq
cp .env.example .env
# Edite .env e adicione sua GROQ_API_KEY
```

### Executar

```bash
poetry run python src/main.py
```

## 🧪 Testes

```bash
# Todos os testes
poetry run pytest

# Com cobertura
poetry run pytest --cov=src --cov-report=html
```

## 📚 Documentação

- **[SETUP.md](./docs/SETUP.md)** - Configuração detalhada e troubleshooting
- **[ARQUITETURA.md](./docs/ARQUITETURA.md)** - Design técnico
- **[CONTRIBUTING.md](./docs/CONTRIBUTING.md)** - Como contribuir
- **[tests/README.md](./tests/README.md)** - Guia de testes

## 📦 Stack

- **LangChain** - Framework LLM
- **LangGraph** - Orquestração de agentes
- **Groq API** - Inference
- **Rich** - CLI interativa
- **pytest** - Testes automatizados




