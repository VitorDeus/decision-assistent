"""
Configuração de testes unitários (unit tests).

Este arquivo contém fixtures ESPECÍFICAS para testes unitários:
- Mocks de dependências externas (LLM, API, banco de dados)
- Fixtures de isolamento de componentes
- Mocks de StateGraph, ChatGroq, etc

Fixtures compartilhadas entre unit e integration estão em tests/conftest.py
"""

import pytest
from unittest.mock import MagicMock


# ============================================================================
# FIXTURES: MOCKS DE DEPENDÊNCIAS EXTERNAS
# ============================================================================


@pytest.fixture
def mock_llm():
    """
    Mock da classe ChatGroq para evitar chamadas reais à API.
    
    Usado por: testes que precisam de instância de LLM isolada.
    Retorna: MagicMock que simula comportamento do ChatGroq.
    """
    mock = MagicMock()
    mock.invoke = MagicMock(
        return_value=MagicMock(content="Resposta mockada do LLM")
    )
    mock.bind = MagicMock(return_value=mock)
    return mock


@pytest.fixture
def mock_chatgroq_class(monkeypatch):
    """
    Mock da classe ChatGroq no módulo main.
    
    Usado por: testes que instanciam ChatGroq via __init__.
    Monkeypatches a classe inteira para retornar mock_llm.
    """
    mock_instance = MagicMock()
    mock_instance.invoke = MagicMock(
        return_value=MagicMock(content="Resposta do mock ChatGroq")
    )
    mock_instance.bind = MagicMock(return_value=mock_instance)
    
    def mock_constructor(*args, **kwargs):
        return mock_instance
    
    monkeypatch.setattr("main.ChatGroq", mock_constructor)
    return mock_instance


@pytest.fixture
def mock_stategraph_class(monkeypatch):
    """
    Mock da classe StateGraph do LangGraph.
    
    Usado por: testes de GraphApp que constroem grafos.
    Simula toda a API de construção de grafo (add_node, add_edge, compile).
    """
    # Mock do builder retornado por StateGraph()
    mock_builder = MagicMock()
    mock_builder.add_node = MagicMock(return_value=mock_builder)
    mock_builder.add_edge = MagicMock(return_value=mock_builder)
    
    # Mock do grafo compilado
    mock_compiled_graph = MagicMock()
    mock_compiled_graph.invoke = MagicMock(
        return_value={"messages": [MagicMock(content="Resposta")]}
    )
    
    mock_builder.compile = MagicMock(return_value=mock_compiled_graph)
    
    # Monkeypatch StateGraph para retornar o builder
    def mock_stategraph_constructor(*args, **kwargs):
        return mock_builder
    
    monkeypatch.setattr("main.StateGraph", mock_stategraph_constructor)
    return mock_builder


@pytest.fixture
def mock_memory_saver_class(monkeypatch):
    """
    Mock da classe MemorySaver para persistência.
    
    Usado por: testes que verificam checkpoint e memória persistente.
    """
    mock_saver = MagicMock()
    monkeypatch.setattr("main.MemorySaver", MagicMock(return_value=mock_saver))
    return mock_saver


# ============================================================================
# FIXTURES: DADOS E ESTADOS MOCKADOS
# ============================================================================


@pytest.fixture
def mock_graph_response():
    """
    Mock completo de resposta do grafo com 3 assistentes.
    
    Usado por: testes unitários de GraphApp.ask() que precisam validar
    parsing de respostas e formatting.
    
    Estrutura: {"messages": [user_msg, optimus_msg, bumblebee_msg, ratchet_msg]}
    """
    return {
        "messages": [
            MagicMock(
                content="Input do usuário: Como tomar uma decisão?",
                type="HumanMessage"
            ),
            MagicMock(
                content="Resposta do Optimus sobre análise lógica",
                type="AIMessage"
            ),
            MagicMock(
                content="Resposta do Bumblebee sobre perspectiva humana",
                type="AIMessage"
            ),
            MagicMock(
                content="Resposta do Ratchet sobre solução pragmática",
                type="AIMessage"
            )
        ]
    }


@pytest.fixture
def mock_empty_graph_response():
    """
    Mock de resposta vazia do grafo.
    
    Usado por: testes de edge cases como inputs vazios ou erro na API.
    """
    return {"messages": []}


@pytest.fixture
def mock_single_node_response():
    """
    Mock de resposta com apenas 1 nó respondido (simulando falha parcial).
    
    Usado por: testes de recuperação de erro quando alguns nós falham.
    """
    return {
        "messages": [
            MagicMock(content="Input do usuário: Pergunta?", type="HumanMessage"),
            MagicMock(content="Apenas Optimus respondeu", type="AIMessage")
        ]
    }


# ============================================================================
# FIXTURES: CONFIGURAÇÃO DE TESTE
# ============================================================================


@pytest.fixture
def unit_test_marker():
    """
    Marcador para identificar que este é um teste unitário.
    
    Usado por: hooks do pytest que precisam identificar tipo de teste.
    """
    return "unit"


def pytest_collection_modifyitems(items):
    """
    Hook do pytest: marca automaticamente testes da pasta unit/.
    
    Adiciona marcador @pytest.mark.unit a todos os testes em tests/unit/
    """
    for item in items:
        if "unit" in str(item.fspath):
            item.add_marker(pytest.mark.unit)
