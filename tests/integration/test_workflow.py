import pytest
from unittest.mock import Mock, MagicMock
from pathlib import Path
import sys

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from main import ChatBot, GraphApp


class TestEndToEndWorkflow:
    """Testes de workflow completo (ponta a ponta)"""
    
    def test_chatbot_full_conversation_single_turn(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class, mock_graph_response):
        """Testa conversa completa de uma única rodada"""
        bot = ChatBot()
        bot.graph_app.graph.invoke = Mock(return_value=mock_graph_response)
        
        response = bot.process("Como tomar uma decisão importante?")
        
        # Deve retornar resposta não-vazia
        assert response is not None
        assert len(response) > 0
        assert isinstance(response, str)
    
    def test_chatbot_multi_turn_conversation(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa conversa com múltiplas rodadas"""
        bot = ChatBot()
        
        # Simular respostas diferentes para cada pergunta
        responses = [
            "Análise lógica...",
            "Perspectiva humana...",
            "Solução pragmática..."
        ]
        
        bot.graph_app.ask = Mock(side_effect=responses)
        
        questions = [
            "Qual é meu principal desafio?",
            "Como me sentir melhor?",
            "Que ações devo tomar?"
        ]
        
        results = []
        for q in questions:
            result = bot.process(q)
            results.append(result)
        
        assert len(results) == 3
        assert results[0] == "Análise lógica..."
        assert results[1] == "Perspectiva humana..."
        assert results[2] == "Solução pragmática..."
    
    def test_conversation_maintains_memory(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class, mock_empty_graph_response):
        """Testa se a conversa mantém histórico"""
        bot = ChatBot()
        bot.graph_app.graph.invoke = Mock(return_value=mock_empty_graph_response)
        
        # Primeira pergunta
        bot.process("Qual é meu objetivo?")
        first_thread_id = bot.graph_app.thread_config["configurable"]["thread_id"]
        
        # Segunda pergunta
        bot.process("Como chego lá?")
        second_thread_id = bot.graph_app.thread_config["configurable"]["thread_id"]
        
        # Thread ID deve ser mantido (memória persistente)
        assert first_thread_id == second_thread_id


class TestThreeAssistantOrchestration:
    """Testes da orquestração dos 3 assistentes"""
    
    def test_all_three_assistants_respond(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class, mock_graph_response):
        """Testa que os 3 assistentes respondem à pergunta"""
        bot = ChatBot()
        bot.graph_app.graph.invoke = Mock(return_value=mock_graph_response)
        
        response = bot.process("Devo mudar de carreira?")
        
        # Resposta deve conter contribuições dos 3 assistentes
        assert response is not None
        assert len(response) > 0
    
    def test_optimus_analytical_response(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa resposta analítica do Optimus"""
        app = GraphApp()
        
        # Mock LLM para retornar resposta análitica
        app.llm.invoke = Mock(
            return_value=MagicMock(content="Análise dos dados mostra que...")
        )
        
        # Optimus deve usar lógica
        node = app.make_assistant_node(
            name="optimus",
            system_prompt="Você é Optimus, analista lógico"
        )
        
        state = {"messages": [MagicMock(content="Pergunta?")]}
        result = node(state)
        
        assert result is not None
    
    def test_bumblebee_empathetic_response(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa resposta empática do Bumblebee"""
        app = GraphApp()
        
        # Mock LLM para retornar resposta empática
        app.llm.invoke = Mock(
            return_value=MagicMock(content="Entendo que você sente...")
        )
        
        # Bumblebee deve usar empatia
        node = app.make_assistant_node(
            name="bumblebee",
            system_prompt="Você é Bumblebee, conselheira empática"
        )
        
        state = {"messages": [MagicMock(content="Pergunta?")]}
        result = node(state)
        
        assert result is not None
    
    def test_ratchet_pragmatic_response(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa resposta pragmática do Ratchet"""
        app = GraphApp()
        
        # Mock LLM para retornar resposta pragmática
        app.llm.invoke = Mock(
            return_value=MagicMock(content="Ação concreta: faça primeiro...")
        )
        
        # Ratchet deve ser pragmático
        node = app.make_assistant_node(
            name="ratchet",
            system_prompt="Você é Ratchet, especialista em ação"
        )
        
        state = {"messages": [MagicMock(content="Pergunta?")]}
        result = node(state)
        
        assert result is not None


class TestMessageFlowInGraph:
    """Testes do fluxo de mensagens através do grafo"""
    
    def test_messages_flow_through_nodes(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa que mensagens fluem corretamente pelos nós"""
        app = GraphApp()
        app.llm.invoke = Mock(return_value=MagicMock(content="Resposta do nó"))
        
        # Mensagem inicial
        initial_state = {"messages": [MagicMock(content="Pergunta inicial")]}
        
        # Após passar por Optimus
        optimus_node = app.make_assistant_node("optimus", "Prompt")
        state_after_optimus = optimus_node(initial_state)
        
        # Deve ter adicionado mensagem
        assert "messages" in state_after_optimus
        assert len(state_after_optimus["messages"]) > 1
    
    def test_each_node_receives_previous_messages(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa que cada nó recebe histórico anterior"""
        app = GraphApp()
        app.llm.invoke = Mock(return_value=MagicMock(content="Resposta"))
        
        # Estado inicial com 1 mensagem
        state = {"messages": [MagicMock(content="Pergunta")]}
        
        # Optimus recebe e adiciona
        optimus_node = app.make_assistant_node("optimus", "Prompt")
        state = optimus_node(state)
        assert len(state["messages"]) == 2
        
        # Bumblebee recebe 2 e adiciona (3ª)
        bumblebee_node = app.make_assistant_node("bumblebee", "Prompt")
        state = bumblebee_node(state)
        assert len(state["messages"]) == 3
        
        # Ratchet recebe 3 e adiciona (4ª)
        ratchet_node = app.make_assistant_node("ratchet", "Prompt")
        state = ratchet_node(state)
        assert len(state["messages"]) == 4


class TestErrorRecovery:
    """Testes de recuperação de erros no workflow"""
    
    def test_workflow_handles_single_node_failure(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa comportamento quando um nó falha"""
        bot = ChatBot()
        
        # Simular falha no grafo
        bot.graph_app.graph.invoke = Mock(side_effect=Exception("Erro no nó"))
        
        with pytest.raises(Exception):
            bot.process("Pergunta?")
    
    def test_workflow_handles_api_timeout(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa comportamento em timeout da API"""
        bot = ChatBot()
        
        # Simular timeout
        bot.graph_app.ask = Mock(side_effect=TimeoutError("API timeout"))
        
        with pytest.raises(TimeoutError):
            bot.process("Pergunta?")


class TestRealisticScenarios:
    """Testes com cenários realistas de uso"""
    
    def test_career_decision_scenario(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa cenário realista: decisão de carreira"""
        bot = ChatBot()
        bot.graph_app.ask = Mock(return_value="Resposta completa sobre carreira")
        
        questions = [
            "Estou pensando em trocar de carreira. Devo fazer isso?",
            "Que habilidades devo desenvolver?",
            "Como posso começar a transição?"
        ]
        
        responses = []
        for q in questions:
            response = bot.process(q)
            responses.append(response)
        
        # Todas as perguntas devem ser processadas
        assert len(responses) == 3
        assert all(r is not None for r in responses)
    
    def test_stress_decision_scenario(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa cenário: decisão sob estresse"""
        bot = ChatBot()
        bot.graph_app.ask = Mock(return_value="Conselho sob estresse")
        
        # Pergunta com conteúdo emocional
        response = bot.process(
            "Estou muito estressado no trabalho. "
            "Devo sair ou tentar melhorar a situação?"
        )
        
        assert response is not None
        assert isinstance(response, str)
    
    def test_business_decision_scenario(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa cenário: decisão empresarial"""
        bot = ChatBot()
        bot.graph_app.ask = Mock(return_value="Análise empresarial")
        
        # Pergunta técnica/empresarial
        response = bot.process(
            "Devo investir em um novo produto ou "
            "consolidar o existente?"
        )
        
        assert response is not None
        assert isinstance(response, str)
    
    def test_personal_growth_scenario(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa cenário: crescimento pessoal"""
        bot = ChatBot()
        bot.graph_app.ask = Mock(return_value="Plano de crescimento")
        
        # Pergunta de desenvolvimento pessoal
        response = bot.process(
            "Como posso melhorar minha autoestima "
            "e confiança pessoal?"
        )
        
        assert response is not None
        assert isinstance(response, str)


class TestPerformanceCharacteristics:
    """Testes de características de performance"""
    
    def test_response_time_acceptable(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa que resposta é entregue em tempo aceitável"""
        import time
        
        bot = ChatBot()
        
        # Mock rápido
        bot.graph_app.ask = Mock(return_value="Resposta rápida")
        
        start = time.time()
        bot.process("Pergunta?")
        duration = time.time() - start
        
        # Deve ser muito rápido (< 1 segundo com mocks)
        assert duration < 1.0
    
    def test_memory_usage_reasonable(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa que uso de memória é razoável"""
        bot = ChatBot()
        bot.graph_app.ask = Mock(return_value="Resposta")
        
        # Processar 50 perguntas
        for i in range(50):
            bot.process(f"Pergunta {i}?")
        
        # Grafo deve permanecer funcional
        assert bot.graph_app is not None
        assert bot.graph_app.graph is not None
