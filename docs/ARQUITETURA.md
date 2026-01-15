# 🤖 Arquitetura do Chatbot com LangGraph

## 📋 Visão Geral

Este projeto implementa um **chatbot multi-agente no terminal** que:
- Permite ao usuário interagir com três assistentes IA diferentes
- Mantém **memória de conversa** (contexto)
- Usa **LangGraph** para orquestração de agentes
- Roda completamente no terminal com interface visual (Rich)

---

## 🏗️ Arquitetura do Sistema

```
┌─────────────────────────────────────────────────────┐
│           TERMINAL / CLI Interface                  │
│         (Rich Console - Prompts Coloridos)          │
└──────────────────┬──────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────┐
│              ChatBot (Orquestrador)                 │
│        Gerencia fluxo de conversas                  │
└──────────────────┬──────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────┐
│          GraphApp (LangGraph)                       │
│  ┌────────────────────────────────────────────────┐ │
│  │  START ──► Optimus ──► Bumblebee ──► Ratchet ─┼─┼─► END
│  │          (Análise)   (Humano)    (Pragmático) │ │
│  │                                                 │ │
│  │  - Memória: MemorySaver                        │ │
│  │  - Estado: MessagesState (histórico)           │ │
│  └────────────────────────────────────────────────┘ │
└──────────────────┬──────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────┐
│      LLM (Language Model)                           │
│  ChatGroq (Llama 3.3 70B - Versátil)               │
│  URL: https://api.groq.com/openai/v1/              │
└─────────────────────────────────────────────────────┘
```

---

## 🔑 Conceitos Principais

### 1️⃣ **LangGraph - Orquestração de Agentes**

#### O que é?
LangGraph é um framework para construir **fluxos de agentes complexos** com estados e transições definidas.

#### Por que usamos?
```python
# ❌ Sem LangGraph: difícil gerenciar múltiplos agentes
resposta1 = assistant1.ask(prompt)
resposta2 = assistant2.ask(prompt)  # Perde contexto de resposta1

# ✅ Com LangGraph: fluxo automático e com memória
graph = StateGraph(MessagesState)
graph.add_node("assistant1", node1)
graph.add_node("assistant2", node2)
graph.add_edge("assistant1", "assistant2")
```

#### Decisão no projeto:
```python
builder = StateGraph(MessagesState)

# Nós: pontos de processamento
builder.add_node("optimus", optimus_node)
builder.add_node("bumblebee", bumblebee_node)
builder.add_node("ratchet", ratchet_node)

# Arestas: conexões entre nós
builder.add_edge(START, "optimus")        # Começa aqui
builder.add_edge("optimus", "bumblebee")  # Fluxo
builder.add_edge("bumblebee", "ratchet")  # Continua
builder.add_edge("ratchet", END)          # Termina aqui
```

**Conceito**: É como um **grafo de estados** - cada nó é um agente, cada aresta é uma transição.

---

### 2️⃣ **MessagesState - Memória de Curto Prazo**

#### O que é?
Uma estrutura que mantém **histórico de mensagens** (conversa).

#### Por que usamos?
```python
# ❌ Sem memória:
User: "Olá"
Bot: "Oi! Sou o Optimus"
User: "Qual é o meu nome?"
Bot: "Não sei, não me lembro de nada"

# ✅ Com MessagesState:
# O bot mantém histórico e pode referenciar conversas anteriores
```

#### Implementação:
```python
from langgraph.graph import MessagesState

# MessagesState é um Pydantic model que armazena:
state = {
    "messages": [
        {"role": "user", "content": "Olá"},
        {"role": "assistant", "content": "Oi! Sou Optimus"},
        {"role": "user", "content": "Como você se chama?"}
    ]
}
```

**Conceito**: É um **contexto compartilhado** que passa entre nós do grafo.

---

### 3️⃣ **MemorySaver - Persistência entre Sessões**

#### O que é?
Um **checkpointer** que salva o estado do grafo.

#### Por que usamos?
```python
from langgraph.checkpoint.memory import MemorySaver

memory = MemorySaver()
graph = builder.compile(checkpointer=memory)

# Isso permite:
# - Pausar e retomar conversas
# - Histórico persistente
# - Recuperação de estados anteriores
```

**Conceito**: É como um **save point** em um jogo.

---

### 4️⃣ **ChatGroq - LLM Gratuito e Rápido**

#### Por que Groq em vez de OpenAI?
| Aspecto | Groq | OpenAI |
|--------|------|--------|
| **Custo** | Gratuito ✅ | Pago ❌ |
| **Velocidade** | 10x mais rápido | Padrão |
| **Modelos** | Llama, Mistral | GPT |
| **Setup** | Sem cartão | Cartão obrigatório |

#### Implementação:
```python
from langchain_groq import ChatGroq

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0.7,  # Criatividade (0=determinístico, 1=criativo)
    api_key=api_key
)
```

**Decisão**: Groq oferece **melhor custo-benefício** para prototipagem.

---

### 5️⃣ **Três Assistentes com Personalidades Diferentes**

#### Arquitetura:
```python
def make_assistant_node(self, system_prompt):
    """Factory para criar nós de assistentes"""
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),  # Personalidade
        ("human", "{messages}")      # Input do usuário
    ])
    chain = prompt | self.llm
    
    def assistant_node(state: MessagesState):
        response = chain.invoke({"messages": state["messages"]})
        return {"messages": response}
    
    return assistant_node
```

#### Decisão:
```python
# Assistente 1: Optimus (análise lógica)
optimus_node = self.make_assistant_node(
    """Você é OPTIMUS, um assistente ANALÍTICO e LÓGICO.
    Sua força é fornecer análise de dados, custo-benefício..."""
)

# Assistente 2: Bumblebee (perspectiva humanista)
bumblebee_node = self.make_assistant_node(
    """Você é BUMBLEBEE, um assistente EMPÁTICO e HUMANISTA.
    Sua força é considerar o fator humano, bem-estar..."""
)

# Assistente 3: Ratchet (pragmatismo técnico)
ratchet_node = self.make_assistant_node(
    """Você é RATCHET, um assistente PRAGMÁTICO e TÉCNICO.
    Sua força é dar conselhos práticos e viáveis..."""
)
```

**Conceito**: **Prompts diferentes** = **comportamentos diferentes**. Cada nó aplica sua própria perspectiva.

---

### 6️⃣ **Rich Console - Interface no Terminal**

#### Por que Rich?
```python
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt

# ❌ Sem Rich:
print("Bot:", resposta)

# ✅ Com Rich:
console.print(Panel(
    f"[bold white]{resposta}[/bold white]",
    title="[bold green]Bot[/bold green]",
    style="green"
))
```

**Resultado**: Interface colorida e profissional no terminal! 🎨

---

### 7️⃣ **Fluxo de Execução Completo**

#### Passo a passo:

```
1. Usuário digita: "Como melhorar produtividade?"
                        │
                        ▼
2. Estado inicial criado:
   initial_state = {"messages": ["Como melhorar produtividade?"]}
                        │
                        ▼
3. Graph.invoke() é chamado
                        │
                        ▼
4. START → Nó "optimus" (Análise Lógica)
   - Recebe: {"messages": ["Como melhorar..."]}
   - Processa com LLM usando prompt de Optimus
   - Retorna: {"messages": [..., resposta_optimus]}
                        │
                        ▼
5. "optimus" → "bumblebee" (Perspectiva Humana)
   - Recebe: histórico completo (incluindo resposta do Optimus)
   - Processa com LLM usando prompt de Bumblebee
   - Retorna: {"messages": [..., resposta_bumblebee]}
                        │
                        ▼
6. "bumblebee" → "ratchet" (Solução Pragmática)
   - Recebe: histórico completo (todas as respostas anteriores)
   - Processa com LLM usando prompt de Ratchet
   - Retorna: {"messages": [..., resposta_ratchet]}
                        │
                        ▼
7. "ratchet" → END
   - Final response retorna: response["messages"][-3:]
                        │
                        ▼
8. Respostas exibidas no terminal
```

---

## 💾 Estrutura de Dados

### MessagesState (Histórico):
```python
{
    "messages": [
        BaseMessage(
            role="user",
            content="Como melhorar produtividade?"
        ),
        BaseMessage(
            role="assistant",
            content="Optimus: Análise de métricas, ROI..."
        ),
        BaseMessage(
            role="assistant",
            content="Bumblebee: Bem-estar, motivação..."
        ),
        BaseMessage(
            role="assistant",
            content="Ratchet: Passos práticos, ferramentas..."
        )
    ]
}
```

### Thread Config (Sessão):
```python
self.thread = {
    "configurable": {
        "thread_id": "fixed"  # ID da conversa
    }
}
```

---

## 🔄 Por que três assistentes?

### Benefícios:
1. **Perspectivas complementares**: Lógica, humanismo, pragmatismo
2. **Decisões melhores**: Análise multifacetada
3. **Enriquecimento**: Respostas mais completas
4. **Aprendizado**: Vê como agentes colaboram
5. **Escalabilidade**: Fácil adicionar mais assistentes

### Exemplo de fluxo:

```
Usuário: "Devo sair do emprego para abrir empresa?"
          │
          ▼
Optimus:  "Análise financeira: ROI, risco, mercado..."
          │
          ▼
Bumblebee: "Impacto emocional, família, bem-estar pessoal..."
          │
          ▼
Ratchet: "Passos práticos: plano, viabilidade, recursos..."
          │
          ▼
Resultado: Decisão informada por 3 ângulos
```

---

## 🚀 Decisões Técnicas Explicadas

| Decisão | Por quê? | Alternativa |
|---------|---------|-------------|
| **LangGraph** | Orquestração clara de agentes | LangChain simples (menos poder) |
| **MessagesState** | Memória automática | Gerenciar histórico manualmente |
| **Groq** | Gratuito e rápido | OpenAI (caro) ou local (lento) |
| **Rich Console** | UX profissional | print() simples |
| **Python 3.14** | Mais recente e otimizado | Python 3.13 (compatibilidade) |
| **Poetry** | Gerenciamento de deps robusto | pip simples (frágil) |
| **3 Assistentes** | Decisões holísticas | 1 assistente (perspectiva única) |

---

## 📈 Como Expandir?

### Adicionar um 4º assistente:
```python
nova_node = self.make_assistant_node(
    """Você é NOVA, um assistente especializado em X...."""
)

builder.add_node("nova", nova_node)
builder.add_edge("ratchet", "nova")
builder.add_edge("nova", END)
```

### Adicionar tomada de decisão dinâmica:
```python
def route_decision(state: MessagesState):
    # Decida qual nó executar baseado no estado
    last_message = state["messages"][-1].content
    
    if "lógica" in last_message.lower():
        return "optimus"
    elif "humano" in last_message.lower():
        return "bumblebee"
    else:
        return "ratchet"

graph.add_conditional_edges(START, route_decision)
```

---

## 🎯 Resumo das Decisões

✅ **LangGraph** → Orquestração de múltiplos agentes  
✅ **MessagesState** → Memória de curto prazo  
✅ **MemorySaver** → Persistência de estado  
✅ **Groq (Llama 3.3)** → LLM gratuito e rápido  
✅ **Três Assistentes** → Perspectivas complementares  
✅ **Rich Console** → Interface profissional  
✅ **Terminal** → Acesso universal sem dependências  

---

## 🔗 Recursos Úteis

- [LangGraph Docs](https://langchain-ai.github.io/langgraph/)
- [Groq API](https://console.groq.com/docs/models)
- [LangChain Prompts](https://python.langchain.com/docs/concepts/prompt_templates/)
- [Rich Library](https://rich.readthedocs.io/)
