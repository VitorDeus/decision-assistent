# 🤝 Contribuindo

Obrigado por considerar contribuir para o **Assistente de Decisões Profissionais**! 

Este documento fornece orientações e informações sobre como contribuir com este projeto.

## 📋 Código de Conduta

Ao contribuir, você concorda em manter um ambiente respeitoso e profissional.

---

## 🚀 Como Começar

### 1. Fork o Repositório

```bash
# Vá para GitHub e clique em "Fork"
# Ou clone o seu fork:
git clone https://github.com/seu-usuario/assistente-decisoes.git
cd assistente-decisoes
```

### 2. Configure o Ambiente

```bash
# Instale dependências
poetry install

# Verifique que funciona
poetry run pytest
poetry run python src/main.py
```

### 3. Crie uma Branch

```bash
# Sempre crie uma branch para sua feature
git checkout -b feature/sua-feature-descritiva

# Exemplos:
# - feature/adicionar-novo-agente
# - fix/corrigir-erro-memoria
# - docs/melhorar-setup
```

---

## 💻 Desenvolvimento

### Padrões de Código

#### Type Hints (Obrigatório)
```python
# ❌ Ruim
def process(data):
    return data.split()

# ✅ Bom
def process(data: str) -> List[str]:
    """Process input data into tokens."""
    return data.split()
```

#### Nomes Descritivos
```python
# ❌ Ruim
m = 0.7
resp = llm.invoke(prompt)

# ✅ Bom
temperature = 0.7
response = llm.invoke(prompt)
```

#### Docstrings em Funções Públicas
```python
def make_assistant_node(self, system_prompt: str) -> Callable:
    """
    Create an assistant node with specific system prompt.
    
    Args:
        system_prompt: System message that defines assistant behavior
        
    Returns:
        A callable that processes state and returns response
        
    Example:
        node = graph.make_assistant_node("Você é um especialista...")
    """
    # implementação
```

#### Organização de Imports
```python
# 1. Standard library
from pathlib import Path
from typing import List

# 2. Third-party
from langchain_groq import ChatGroq
from rich.console import Console

# 3. Local
from src.main import GraphApp
```

---

## ✅ Antes de Fazer PR

### 1. Rode Testes

```bash
# Todos os testes devem passar
poetry run pytest

# Esperado:
# ===== 113 passed in X.XXs =====
```

### 2. Verifique Cobertura

```bash
# Nenhum código novo sem testes
poetry run pytest --cov=src --cov-report=html

# Abra htmlcov/index.html para ver resultado
```

### 3. Formate Código

```bash
# Black para formatação (opcional, mas recomendado)
poetry add --group dev black
poetry run black src/ tests/
```

### 4. Verifique Imports

```bash
# Remova imports não usados (opcional)
poetry add --group dev isort
poetry run isort src/ tests/
```

---

## 📝 Abrindo um Pull Request

### Checklist Antes de Submeter

- [ ] Branch criada com nome descritivo
- [ ] Código segue padrões do projeto
- [ ] Todos os testes passam (`poetry run pytest`)
- [ ] Cobertura mantida ou melhorada
- [ ] Docstrings adicionadas para novas funções públicas
- [ ] Type hints em todo o código novo
- [ ] Commit message clara e descritiva

### Template de PR

```markdown
## Descrição
Breve descrição do que foi feito.

## Tipo
- [ ] Bug fix
- [ ] Feature nova
- [ ] Melhoria de código
- [ ] Documentação

## Mudanças
- Mudança 1
- Mudança 2

## Testing
Como testar as mudanças:
```bash
poetry run pytest tests/unit/test_xxx.py -v
```

## Screenshots (se aplicável)
Coloque screenshots ou output de exemplo.

## Checklist
- [ ] Testes passam
- [ ] Documentação atualizada
- [ ] Não há breaking changes
```

---

## 🧪 Estrutura de Testes

### Padrão de Testes

```python
# tests/unit/test_seu_modulo.py

import pytest
from src.main import SuaClasse

class TestSuaClasse:
    """Testes para SuaClasse"""
    
    def test_inicializacao(self):
        """Test basic initialization"""
        obj = SuaClasse()
        assert obj is not None
    
    def test_metodo_com_entrada_valida(self):
        """Test with valid input"""
        obj = SuaClasse()
        resultado = obj.metodo("input")
        assert resultado == "esperado"
    
    def test_metodo_com_entrada_invalida(self):
        """Test with invalid input"""
        obj = SuaClasse()
        with pytest.raises(ValueError):
            obj.metodo(None)
```

### Onde Adicionar Testes

| Tipo | Localização | Quando |
|------|-------------|--------|
| Unitários | `tests/unit/` | Teste funções isoladas |
| Integração | `tests/integration/` | Teste fluxos completos |
| Fixtures | `tests/fixtures/` | Dados reutilizáveis |

---

## 🏗️ Contribuindo Features

### Adicionar um Novo Assistente

1. **Modifique `src/main.py`**:
```python
def build_graph(self):
    novo_assistente = self.make_assistant_node(
        """Você é NOVO, um assistente especializado em X."""
    )
    
    builder.add_node("novo", novo_assistente)
    builder.add_edge("anterior_assistente", "novo")
    builder.add_edge("novo", END)
```

2. **Adicione Testes**:
```python
# tests/unit/test_graph_app.py
def test_novo_assistente(mock_chatgroq_class):
    """Test novo assistente behavior"""
    app = GraphApp()
    result = app.ask("test question")
    assert "novo" in result.lower()
```

3. **Atualize Documentação**:
- Edite `docs/ARQUITETURA.md` para documentar novo agente
- Atualize exemplos em `README.md` se necessário

### Corrigir um Bug

1. **Crie teste que reproduz o bug**:
```python
def test_bug_scenario(self):
    """Reproduz o bug"""
    # Setup
    app = GraphApp()
    # Ação que causa bug
    result = app.ask("input que causa bug")
    # Assert esperado (que falhará inicialmente)
    assert resultado == "esperado"
```

2. **Corrija o código** até o teste passar

3. **Verifique que não quebrou outros testes**:
```bash
poetry run pytest
```

---

## 📚 Documentação

### Quando Documentar

- ✅ Toda função/classe pública
- ✅ Mudanças significativas de comportamento
- ✅ Novas features
- ✅ Erros corridos que não são óbvios

### Formato de Docstring

```python
def sua_funcao(param1: str, param2: int) -> dict:
    """
    Descrição breve em uma linha.
    
    Descrição mais longa se necessário.
    Explicar por que existe, quando usar, etc.
    
    Args:
        param1: Descrição do param1
        param2: Descrição do param2
        
    Returns:
        Descrição do retorno
        
    Raises:
        ValueError: Quando param1 é vazio
        
    Example:
        >>> sua_funcao("test", 42)
        {'resultado': ...}
    """
```

---

## 🐛 Reportando Bugs

### Onde Reportar

Abra uma issue no GitHub com:

1. **Título descritivo**:
   - ✅ "Bug: ChatBot perde memória após reiniciar"
   - ❌ "Não funciona"

2. **Descrição do bug**:
   ```
   Descrição do comportamento esperado vs atual
   ```

3. **Passos para reproduzir**:
   ```bash
   poetry run python src/main.py
   > Sua pergunta aqui
   > Resposta esperada X, mas obtive Y
   ```

4. **Ambiente**:
   ```
   - Python: 3.14
   - Poetry: 2.0
   - SO: Windows/Mac/Linux
   ```

---

## 💡 Ideias de Contribuições

Se não sabe o que contribuir, aqui estão ideias:

### Fácil
- [ ] Melhorar documentação
- [ ] Adicionar exemplos
- [ ] Corrigir typos
- [ ] Melhorar docstrings

### Médio
- [ ] Adicionar novo teste
- [ ] Refatorar código repetido
- [ ] Melhorar performance
- [ ] Adicionar type hints

### Desafiador
- [ ] Novo assistente especializado
- [ ] Novo tipo de memória
- [ ] Integração com outra LLM
- [ ] Web interface

---

## ❓ Perguntas?

Se tiver dúvidas:

1. **Veja documentação existente**: `docs/` e `README.md`
2. **Abra uma discussion**: GitHub Discussions
3. **Abra uma issue**: Para bugs e features

---

## 🙏 Agradecimentos

Obrigado por contribuir! Contribuições de todas as formas (código, documentação, testes) são bem-vindas! 

**Happy coding! 🚀**
