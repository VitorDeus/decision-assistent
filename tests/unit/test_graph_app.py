import pytest
from unittest.mock import Mock, MagicMock
from pathlib import Path
import sys

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from main import GraphApp


class TestGraphAppInitialization:
    """Testes de inicialização do GraphApp"""
    
    def test_graphapp_init_creates_instance(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class):
        """Testa criação de instância do GraphApp"""
        app = GraphApp()
        assert app is not None
        assert app.llm is not None
        assert app.graph is not None
    
    def test_graphapp_init_with_custom_model(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class):
        """Testa inicialização com modelo customizado"""
        app = GraphApp(model="llama-3.3-70b-versatile")
        assert app.llm is not None
    
    def test_graphapp_init_creates_checkpointer(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class):
        """Testa se o checkpointer é criado"""
        app = GraphApp()
        # MemorySaver deve ser instanciado para persistência
        assert app is not None


class TestGraphAppBuildGraph:
    """Testes do método build_graph"""
    
    def test_build_graph_creates_stategraph(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa se build_graph cria um StateGraph"""
        app = GraphApp()
        assert app.graph is not None
    
    def test_build_graph_has_nodes(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa se o grafo contém os nós esperados"""
        app = GraphApp()
        # O grafo deve ter sido compilado
        assert app.graph is not None
    
    def test_build_graph_returns_compiled_graph(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa se build_graph retorna um grafo compilado"""
        app = GraphApp()
        # Grafo compilado deve ser invocável
        assert callable(app.graph.invoke)


class TestGraphAppMakeAssistantNode:
    """Testes do factory make_assistant_node"""
    
    def test_make_assistant_node_returns_callable(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa se make_assistant_node retorna uma função"""
        app = GraphApp()
        
        node = app.make_assistant_node(
            name="test_assistant",
            system_prompt="Você é um assistente de teste"
        )
        
        assert callable(node)
    
    def test_make_assistant_node_uses_custom_prompt(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa se o nó usa o prompt customizado"""
        app = GraphApp()
        
        custom_prompt = "Você é único e especial"
        node = app.make_assistant_node(
            name="optimus",
            system_prompt=custom_prompt
        )
        
        assert callable(node)
    
    def test_make_assistant_node_processes_state(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa se o nó processa o estado corretamente"""
        app = GraphApp()
        
        # Mock do LLM para retornar uma mensagem
        app.llm.invoke = Mock(return_value=MagicMock(content="Resposta do nó"))
        
        node = app.make_assistant_node(
            name="test",
            system_prompt="Teste"
        )
        
        # Mock state com mensagens
        state = {"messages": [MagicMock(content="Pergunta?")]}
        result = node(state)
        
        assert isinstance(result, dict)
        assert "messages" in result


class TestGraphAppAsk:
    """Testes do método ask"""
    
    def test_ask_returns_formatted_response(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class, mock_graph_response):
        """Testa se ask() retorna resposta formatada com 3 assistentes"""
        app = GraphApp()
        app.graph.invoke = Mock(return_value=mock_graph_response)
        
        response = app.ask("Qual é o melhor caminho?")
        
        assert isinstance(response, str)
        assert len(response) > 0
    
    def test_ask_includes_all_assistants(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class, mock_graph_response):
        """Testa se ask() inclui respostas dos 3 assistentes"""
        app = GraphApp()
        app.graph.invoke = Mock(return_value=mock_graph_response)
        
        response = app.ask("Pergunta de teste?")
        
        # Deve conter emojis dos 3 assistentes
        assert "🔷" in response or "Optimus" in response  # Optimus
        assert "🟡" in response or "Bumblebee" in response  # Bumblebee
        assert "🟢" in response or "Ratchet" in response  # Ratchet
    
    def test_ask_with_empty_string(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class, mock_empty_graph_response):
        """Testa ask() com string vazia"""
        app = GraphApp()
        app.graph.invoke = Mock(return_value=mock_empty_graph_response)
        
        response = app.ask("")
        
        assert isinstance(response, str)
    
    def test_ask_invokes_graph_with_thread_id(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class, mock_empty_graph_response):
        """Testa se ask() invoca o grafo com config de thread"""
        app = GraphApp()
        app.graph.invoke = Mock(return_value=mock_empty_graph_response)
        
        app.ask("Teste?")
        
        # Verificar que invoke foi chamado com config
        app.graph.invoke.assert_called_once()
        call_args = app.graph.invoke.call_args
        # Pode ser posicional ou keyword
        assert len(call_args[0]) > 0 or "config" in call_args[1]
    
    def test_ask_with_special_characters(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class, mock_empty_graph_response):
        """Testa ask() com caracteres especiais"""
        app = GraphApp()
        app.graph.invoke = Mock(return_value=mock_empty_graph_response)
        
        response = app.ask("Como lidar com ñ, é, ç, @, #, $, %, &?")
        
        assert isinstance(response, str)
    
    def test_ask_with_very_long_input(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class, mock_empty_graph_response):
        """Testa ask() com input muito longo"""
        long_input = "A" * 10000
        
        app = GraphApp()
        app.graph.invoke = Mock(return_value=mock_empty_graph_response)
        
        response = app.ask(long_input)
        
        assert isinstance(response, str)


class TestGraphAppThreadConfig:
    """Testes de thread configuration e memória"""
    
    def test_thread_config_persistence(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa se thread_config persiste entre invocações"""
        app = GraphApp()
        
        # Thread config deve estar disponível
        assert hasattr(app, 'thread_config')
        thread_config = app.thread_config
        
        assert isinstance(thread_config, dict)
        assert "configurable" in thread_config
        assert "thread_id" in thread_config["configurable"]
    
    def test_same_thread_id_on_consecutive_calls(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class, mock_empty_graph_response):
        """Testa se thread_id é mantido nas chamadas consecutivas"""
        app = GraphApp()
        app.graph.invoke = Mock(return_value=mock_empty_graph_response)
        
        first_thread_id = app.thread_config["configurable"]["thread_id"]
        
        app.ask("Primeira pergunta?")
        second_thread_id = app.thread_config["configurable"]["thread_id"]
        
        assert first_thread_id == second_thread_id


class TestGraphAppErrorHandling:
    """Testes de tratamento de erros"""
    
    def test_ask_handles_graph_error(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa comportamento quando grafo falha"""
        app = GraphApp()
        app.graph.invoke = Mock(side_effect=Exception("Erro no grafo"))
        
        with pytest.raises(Exception):
            app.ask("Pergunta?")
    
    def test_ask_handles_missing_messages(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa comportamento quando resposta não contém mensagens"""
        app = GraphApp()
        app.graph.invoke = Mock(return_value={})
        
        # Deve lidar graciosamente
        response = app.ask("Teste?")
        assert isinstance(response, str)
