"""
Respostas mockadas dos assistentes para uso em testes.

Fornece respostas de exemplo que simulam o comportamento dos 3 assistentes
(Optimus, Bumblebee, Ratchet) sem precisar chamar a API real.
"""

from unittest.mock import MagicMock


# ============================================================================
# RESPOSTAS INDIVIDUAIS POR ASSISTENTE
# ============================================================================

OPTIMUS_ANALYTICAL_RESPONSES = [
    "Análise lógica: Baseado nos dados disponíveis, podemos ver que...",
    "Perspectiva analítica: A decomposição do problema mostra que...",
    "Conclusão baseada em evidências: Os fatos indicam que...",
]

BUMBLEBEE_EMPATHETIC_RESPONSES = [
    "Entendo que você se sinta assim. É natural quando enfrentamos mudanças...",
    "Sua preocupação é totalmente válida. Muitas pessoas passam por situações similares...",
    "Reconheço que isso é desafiador para você. Vamos explorar seus sentimentos...",
]

RATCHET_PRAGMATIC_RESPONSES = [
    "Ação concreta: Primeiro faça X, depois Y, depois Z. Começamos segunda-feira.",
    "Plano executável: Precisamos de 3 passos imediatos: 1) ..., 2) ..., 3) ...",
    "Solução prática: Implemente agora a seguinte estratégia...",
]


# ============================================================================
# MOCK MESSAGES PARA TESTES
# ============================================================================

def create_mock_message(content: str, role: str = "assistant") -> MagicMock:
    """
    Cria uma mensagem mockada no formato do LangChain.
    
    Args:
        content: Conteúdo da mensagem
        role: Papel da mensagem ("user", "assistant", etc)
    
    Returns:
        MagicMock com atributos de mensagem LangChain
    """
    msg = MagicMock()
    msg.content = content
    msg.role = role
    msg.type = "AIMessage" if role == "assistant" else "HumanMessage"
    return msg


def create_graph_response_mock(
    user_input: str = "Como tomar uma decisão importante?",
    optimus_response: str = None,
    bumblebee_response: str = None,
    ratchet_response: str = None
) -> dict:
    """
    Cria uma resposta mockada do grafo com 3 assistentes.
    
    Simula o fluxo completo: USER → OPTIMUS → BUMBLEBEE → RATCHET
    
    Args:
        user_input: Pergunta do usuário
        optimus_response: Resposta do Optimus (analítica)
        bumblebee_response: Resposta do Bumblebee (empática)
        ratchet_response: Resposta do Ratchet (pragmática)
    
    Returns:
        dict com estrutura {"messages": [msg1, msg2, msg3, msg4]}
    """
    optimus_response = optimus_response or OPTIMUS_ANALYTICAL_RESPONSES[0]
    bumblebee_response = bumblebee_response or BUMBLEBEE_EMPATHETIC_RESPONSES[0]
    ratchet_response = ratchet_response or RATCHET_PRAGMATIC_RESPONSES[0]
    
    return {
        "messages": [
            create_mock_message(user_input, role="user"),
            create_mock_message(optimus_response, role="assistant"),
            create_mock_message(bumblebee_response, role="assistant"),
            create_mock_message(ratchet_response, role="assistant"),
        ]
    }


# ============================================================================
# RESPOSTAS COMPLETAS FORMATADAS
# ============================================================================

COMPLETE_RESPONSE_EXAMPLE = """
🔷 **Optimus (Análise Lógica):**
Análise dos dados disponíveis mostra que a melhor abordagem é seguir a estratégia X porque...

🟡 **Bumblebee (Perspectiva Humana):**
Entendo que você tem preocupações legítimas. É importante considerar o impacto emocional de...

🟢 **Ratchet (Solução Pragmática):**
Aqui está o plano de ação concreto: Passo 1 - Fazer X; Passo 2 - Fazer Y; Passo 3 - Fazer Z
"""


# ============================================================================
# CENÁRIOS DE TESTE REALISTAS
# ============================================================================

CAREER_CHANGE_SCENARIO = {
    "question": "Devo trocar de carreira? Tenho 15 anos de experiência em TI mas quero fazer design.",
    "optimus": "Análise: Você tem sólida experiência técnica que transfere para design UX. ROI em 2-3 anos.",
    "bumblebee": "Mudar de carreira é assustador. Seus sentimentos são válidos. Essa mudança reflete seus valores reais.",
    "ratchet": "Ação: 1) Faça um curso de UX em 3 meses; 2) Trabalhe projeto paralelo; 3) Negocie transição.",
}

STRESS_DECISION_SCENARIO = {
    "question": "Estou muito estressado no trabalho. Devo sair ou tentar melhorar?",
    "optimus": "Métricas: Se stress > 7/10 e perspectivas < 6 meses, trocar é mais rentável.",
    "bumblebee": "Seu bem-estar é prioridade. O stress que sente é um sinal importante para ouvir.",
    "ratchet": "Próximas ações: 1) Documento problemas específicos; 2) Comunique com gestor; 3) Defina prazo.",
}

BUSINESS_DECISION_SCENARIO = {
    "question": "Devo investir em novo produto ou consolidar o existente?",
    "optimus": "Análise financeira: Produto existente tem margem 30%, novo tem potencial 50% mas risco 60%.",
    "bumblebee": "Considere também o impacto na equipe e na cultura da empresa com essa mudança.",
    "ratchet": "Decisão: Lance MVP do novo em 4 semanas enquanto consolida o existente com 70% recursos.",
}

PERSONAL_GROWTH_SCENARIO = {
    "question": "Como posso melhorar minha autoestima e confiança?",
    "optimus": "Pesquisa mostra que autoconfiança aumenta 40% em 90 dias com prática deliberada de sucesso.",
    "bumblebee": "Sua luta com autoestima é comum e compreendida. Você merece se valorizar mais.",
    "ratchet": "Plano: 1) Diário de sucessos diários (5 min); 2) Desafio pequeno cada semana; 3) Mentorado.",
}
