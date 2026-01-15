"""
Configuração de testes de integração (integration tests).

Este arquivo contém fixtures ESPECÍFICAS para testes de integração:
- Mocks de workflows completos
- Fixtures de cenários realistas
- Mocks que simulam fluxos multi-nó
- Dados de teste para cenários end-to-end

Fixtures compartilhadas entre unit e integration estão em tests/conftest.py
"""

import pytest
from unittest.mock import MagicMock
from tests.fixtures.mock_responses import (
    create_graph_response_mock,
    CAREER_CHANGE_SCENARIO,
    STRESS_DECISION_SCENARIO,
    BUSINESS_DECISION_SCENARIO,
    PERSONAL_GROWTH_SCENARIO,
)


# ============================================================================
# FIXTURES: WORKFLOWS COMPLETOS MOCKADOS
# ============================================================================


@pytest.fixture
def mock_complete_workflow(monkeypatch):
    """
    Mock de um workflow completo do ChatBot.
    
    Usado por: testes que validam conversa multi-turno com memória persistente.
    Simula múltiplas chamadas mantendo thread_id.
    """
    call_count = {"value": 0}
    responses = [
        "Primeira resposta",
        "Segunda resposta com contexto",
        "Terceira resposta confirmando aprendizado"
    ]
    
    def mock_invoke(state, config=None):
        idx = call_count["value"]
        call_count["value"] += 1
        
        if idx < len(responses):
            return create_graph_response_mock(
                user_input=f"Pergunta {idx + 1}",
                optimus_response=f"Optimus: {responses[idx]}",
                bumblebee_response=f"Bumblebee: Entendo seu ponto",
                ratchet_response=f"Ratchet: Ação: {responses[idx]}"
            )
        return {"messages": []}
    
    return mock_invoke


@pytest.fixture
def mock_three_assistant_flow(monkeypatch):
    """
    Mock do fluxo específico dos 3 assistentes.
    
    Usado por: testes que validam orquestração de Optimus → Bumblebee → Ratchet.
    Garante que cada nó contribui com sua perspectiva.
    """
    def mock_invoke(state, config=None):
        user_msg = state.get("messages", [{}])[0]
        user_content = getattr(user_msg, "content", "Pergunta padrão")
        
        return create_graph_response_mock(
            user_input=user_content,
            optimus_response=f"🔷 Optimus analisou: {user_content[:50]}... Conclusão lógica.",
            bumblebee_response=f"🟡 Bumblebee sente: Seus sentimentos sobre essa questão são válidos.",
            ratchet_response=f"🟢 Ratchet propõe: Ação 1, Ação 2, Ação 3. Comece hoje."
        )
    
    return mock_invoke


# ============================================================================
# FIXTURES: CENÁRIOS REALISTAS
# ============================================================================


@pytest.fixture
def scenario_career_change():
    """
    Cenário realista: Decisão de trocar de carreira.
    
    Usado por: testes end-to-end que simulam conversa real sobre mudança profissional.
    """
    return {
        "question": CAREER_CHANGE_SCENARIO["question"],
        "expected_topics": ["experiência", "TI", "design", "mudança"],
        "mock_responses": CAREER_CHANGE_SCENARIO,
    }


@pytest.fixture
def scenario_stress_decision():
    """
    Cenário realista: Decisão sob estresse emocional.
    
    Usado por: testes que validam empatia e suporte emocional do Bumblebee.
    """
    return {
        "question": STRESS_DECISION_SCENARIO["question"],
        "expected_topics": ["estresse", "trabalho", "sair", "melhorar"],
        "mock_responses": STRESS_DECISION_SCENARIO,
    }


@pytest.fixture
def scenario_business_decision():
    """
    Cenário realista: Decisão empresarial com análise.
    
    Usado por: testes que validam análise quantitativa do Optimus.
    """
    return {
        "question": BUSINESS_DECISION_SCENARIO["question"],
        "expected_topics": ["investir", "produto", "consolidar", "mercado"],
        "mock_responses": BUSINESS_DECISION_SCENARIO,
    }


@pytest.fixture
def scenario_personal_growth():
    """
    Cenário realista: Desenvolvimento pessoal e autoconfiança.
    
    Usado por: testes que validam ações concretas do Ratchet.
    """
    return {
        "question": PERSONAL_GROWTH_SCENARIO["question"],
        "expected_topics": ["autoestima", "confiança", "pessoal", "melhorar"],
        "mock_responses": PERSONAL_GROWTH_SCENARIO,
    }


# ============================================================================
# FIXTURES: VALIDAÇÃO DE WORKFLOWS
# ============================================================================


@pytest.fixture
def workflow_validator():
    """
    Validador de workflows para testes de integração.
    
    Usado por: testes que precisam verificar se workflow seguiu caminho esperado.
    Fornece métodos para validar sequência de chamadas, estados, etc.
    """
    class WorkflowValidator:
        def __init__(self):
            self.call_sequence = []
            self.state_history = []
        
        def record_call(self, node_name, state):
            """Registra uma chamada de nó"""
            self.call_sequence.append(node_name)
            self.state_history.append(state.copy() if isinstance(state, dict) else state)
        
        def validate_sequence(self, expected_sequence):
            """Valida se a sequência de chamadas foi a esperada"""
            return self.call_sequence == expected_sequence
        
        def validate_state_progression(self, validator_func):
            """Valida progressão de estado com função customizada"""
            return all(validator_func(s) for s in self.state_history)
        
        def reset(self):
            """Reseta o validador para novo teste"""
            self.call_sequence = []
            self.state_history = []
    
    return WorkflowValidator()


@pytest.fixture
def conversation_tracker():
    """
    Rastreador de conversas multi-turno.
    
    Usado por: testes que validam memória e contexto em múltiplas rodadas.
    """
    class ConversationTracker:
        def __init__(self):
            self.turns = []
            self.thread_id = "test_thread_123"
        
        def add_turn(self, user_input, response):
            """Adiciona uma rodada de conversa"""
            self.turns.append({
                "user": user_input,
                "response": response,
                "turn_number": len(self.turns) + 1
            })
        
        def get_context(self, last_n_turns=2):
            """Retorna contexto das últimas N rodadas"""
            return self.turns[-last_n_turns:]
        
        def validate_memory(self):
            """Valida se memória está sendo mantida corretamente"""
            return len(self.turns) > 0
        
        def reset(self):
            """Reseta rastreador para nova conversa"""
            self.turns = []
    
    return ConversationTracker()


# ============================================================================
# CONFIGURAÇÃO DO PYTEST PARA INTEGRATION TESTS
# ============================================================================


def pytest_collection_modifyitems(items):
    """
    Hook do pytest: marca automaticamente testes de integração.
    
    Adiciona marcador @pytest.mark.integration a todos os testes em tests/integration/
    """
    for item in items:
        if "integration" in str(item.fspath):
            item.add_marker(pytest.mark.integration)
