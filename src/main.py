
# Adiciona destaque e cor ao chat usando Rich
from rich.console import Console
from rich.prompt import Prompt
from rich.panel import Panel

from datetime import datetime
from dotenv import load_dotenv
import os
from pathlib import Path

project_dir = Path(__file__).parent.parent
env_file = project_dir / ".env"
load_dotenv(env_file, override=True)

# langchain
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from langchain_core.output_parsers import StrOutputParser

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import StateGraph, MessagesState, START, END


class ChainApp:
    def __init__(self, model: str = "llama-3.3-70b-versatile"):
        api_key = os.getenv("GROQ_API_KEY")
        self.llm = ChatGroq(model=model, temperature=0.7, api_key=api_key)
        self.chain = self.build_chain()

    def build_chain(self):
        prompt = ChatPromptTemplate.from_messages([
            ("system", "Você é um assistente útil e amigável."),
            ("human", "{question}")
        ])
        chain = ( prompt | self.llm | StrOutputParser() )
        return chain

    def ask(self, prompt: str):
        return self.chain.invoke({ "question": prompt })


class GraphApp:
    def __init__(self, model: str = "llama-3.3-70b-versatile"):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY não foi encontrada! Verifique seu arquivo .env")
        self.llm = ChatGroq(model=model, temperature=0.7, api_key=api_key)
        self.thread = { "configurable": { "thread_id": "fixed" }}
        self.graph = self.build_graph()

    def save_graph_schema(self, graph):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_path = f"graph_{timestamp}.mmd"
        mermaid_code = graph.get_graph(xray=True).draw_mermaid()
        with open(file_path, "w") as f:
            f.write(mermaid_code)

    def make_assistant_node(self, system_prompt):
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "{messages}")
        ])
        chain = ( prompt | self.llm )
        def assistant_node(state: MessagesState) -> MessagesState:
            response = chain.invoke({ "messages": state["messages"]})
            return { "messages": response } 
        return assistant_node

    def build_graph(self):
        # Três assistentes com personalidades diferentes
        optimus = self.make_assistant_node(
            """Você é OPTIMUS, um assistente ANALÍTICO e LÓGICO.
Sua força é fornecer análise de dados, custo-benefício e perspectiva executiva.
Sempre questione com dados. Pense como um CEO.
Seja direto e focado em resultados."""
        )
        
        bumblebee = self.make_assistant_node(
            """Você é BUMBLEBEE, um assistente EMPÁTICO e HUMANISTA.
Sua força é considerar o fator humano, bem-estar e relacionamentos.
Sempre pense nas pessoas envolvidas. Seja empático mas honesto.
Considere qualidade de vida e impacto emocional."""
        )
        
        ratchet = self.make_assistant_node(
            """Você é RATCHET, um assistente PRAGMÁTICO e TÉCNICO.
Sua força é dar conselhos práticos, identificar riscos reais e soluções viáveis.
Pense como um engenheiro: identifique problemas, proponha soluções, teste.
Seja realista sobre o que é possível fazer."""
        )

        builder = StateGraph(MessagesState)
        
        # Adicionar os três nós
        builder.add_node("optimus", optimus)
        builder.add_node("bumblebee", bumblebee)
        builder.add_node("ratchet", ratchet)

        # Definir o fluxo: Optimus → Bumblebee → Ratchet → Fim
        builder.add_edge(START, "optimus")
        builder.add_edge("optimus", "bumblebee")
        builder.add_edge("bumblebee", "ratchet")
        builder.add_edge("ratchet", END)

        memory = MemorySaver()
        graph = builder.compile(checkpointer=memory)
        self.save_graph_schema(graph)
        return graph

    def ask(self, prompt: str):
        initial_state = { "messages": [ prompt ]}
        response = self.graph.invoke(input=initial_state, config=self.thread)
        
        # Retorna todas as respostas dos três assistentes
        messages = response["messages"]
        result = ""
        
        # Filtra apenas respostas dos assistentes (pula a entrada do usuário)
        assistant_count = 0
        for msg in messages[1:]:  # Começa a partir do segundo (primeira é user input)
            if hasattr(msg, 'content'):
                assistant_count += 1
                if assistant_count == 1:
                    result += f"🔷 **OPTIMUS** (Análise Lógica):\n{msg.content}\n\n"
                elif assistant_count == 2:
                    result += f"🟡 **BUMBLEBEE** (Perspectiva Humana):\n{msg.content}\n\n"
                elif assistant_count == 3:
                    result += f"🟢 **RATCHET** (Solução Pragmática):\n{msg.content}\n"
        
        return result


# Classe para processar mensagens do chat
class ChatBot:
    def __init__(self):
        self.llm = GraphApp()
    
    def process(self, user_input: str) -> str:
        return self.llm.ask(user_input)


def main():
    bot = ChatBot()
    console = Console()
    console.print(Panel(
        "🤖 Bem-vindo ao [bold cyan]Assistente de Decisões[/bold cyan]!\n"
        "[green]Faça perguntas para receber 3 perspectivas diferentes[/green]\n"
        "[yellow]Digite 'sair' para encerrar[/yellow]",
        style="bold magenta"
    ))
    
    while True:
        user_input = Prompt.ask("[bold blue]Você[/bold blue]", console=console)
        if user_input.strip().lower() == 'sair':
            console.print("[yellow]Encerrando o chat. Até logo![/yellow]")
            break
        
        console.print("[dim]Processando respostas dos 3 assistentes...[/dim]")
        resposta = bot.process(user_input)
        console.print(Panel(
            f"{resposta}",
            title="[bold green]Respostas[/bold green]",
            style="green"
        ))


if __name__ == "__main__":
    main()
