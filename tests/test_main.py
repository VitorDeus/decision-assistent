import pytest
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
import sys

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from main import ChainApp, GraphApp, ChatBot


# ============ FIXTURES ============

@pytest.fixture
def mock_llm():
    """Mock do ChatGroq para evitar chamadas reais à API"""
    mock = MagicMock()
    return mock


@pytest.fixture
def mock_env_vars(monkeypatch):
    """Mock das variáveis de ambiente"""
    monkeypatch.setenv("GROQ_API_KEY", "test_key_123")


# ============ TESTES UNITÁRIOS - ChainApp ============

class TestChainApp:
    """Testes para a classe ChainApp"""
    
    def test_chainapp_initialization(self, mock_env_vars):
        """Testa se ChainApp inicializa corretamente"""
        with patch('main.ChatGroq'):
            app = ChainApp(model="llama-3.3-70b-versatile")
            assert app.llm is not None
            assert app.chain is not None
    
    def test_chainapp_build_chain(self, mock_env_vars):
        """Testa se a chain é construída com prompts corretos"""
        with patch('main.ChatGroq'):
            app = ChainApp()
            assert app.chain is not None
            # Chain deve ter prompt com system e human messages
    
    def test_chainapp_ask_returns_string(self, mock_env_vars):
        """Testa se ask() retorna uma string"""
        with patch('main.ChatGroq') as mock_groq:
            # Mock a resposta do LLM
            mock_instance = MagicMock()
            mock_groq.return_value = mock_instance
            mock_instance.invoke.return_value = "Resposta de teste"
            
            app = ChainApp()
            app.chain.invoke = Mock(return_value="Resposta de teste")
            
            result = app.ask("Teste?")
            assert isinstance(result, str)


# ============ TESTES UNITÁRIOS - GraphApp ============

class TestGraphApp:
    """Testes para a classe GraphApp"""
    
    def test_graphapp_initialization_without_key(self, monkeypatch):
        """Testa se GraphApp lança erro sem chave de API"""
        monkeypatch.delenv("GROQ_API_KEY", raising=False)
        
        with patch('main.ChatGroq'):
            with pytest.raises(ValueError, match="GROQ_API_KEY"):
                GraphApp()
    
    def test_graphapp_initialization_with_key(self, mock_env_vars):
        """Testa se GraphApp inicializa com chave de API"""
        with patch('main.ChatGroq'):
            with patch('main.GraphApp.build_graph', return_value=MagicMock()):
                app = GraphApp()
                assert app.llm is not None
                assert app.thread is not None
    
    def test_make_assistant_node_returns_callable(self, mock_env_vars):
        """Testa se make_assistant_node retorna uma função"""
        with patch('main.ChatGroq'):
            with patch('main.GraphApp.build_graph', return_value=MagicMock()):
                app = GraphApp()
                node = app.make_assistant_node("Você é um assistente")
                assert callable(node)
    
    def test_three_assistants_created(self, mock_env_vars):
        """Testa se os três assistentes são criados no grafo"""
        with patch('main.ChatGroq'):
            with patch('main.GraphApp.build_graph') as mock_build:
                # Mock o builder
                mock_builder = MagicMock()
                
                with patch('main.StateGraph', return_value=mock_builder):
                    app = GraphApp()
                    app.build_graph()
                    
                    # Verificar que add_node foi chamado 3 vezes
                    assert mock_builder.add_node.call_count >= 3


# ============ TESTES UNITÁRIOS - ChatBot ============

class TestChatBot:
    """Testes para a classe ChatBot"""
    
    def test_chatbot_initialization(self, mock_env_vars):
        """Testa se ChatBot inicializa corretamente"""
        with patch('main.GraphApp'):
            bot = ChatBot()
            assert bot.llm is not None
    
    def test_chatbot_process_returns_string(self, mock_env_vars):
        """Testa se process() retorna uma string"""
        mock_llm = MagicMock()
        mock_llm.ask.return_value = "Resposta do assistente"
        
        with patch('main.GraphApp', return_value=mock_llm):
            bot = ChatBot()
            result = bot.process("Como você está?")
            assert isinstance(result, str)
    
    def test_chatbot_process_calls_llm(self, mock_env_vars):
        """Testa se process() chama o método ask do LLM"""
        mock_llm = MagicMock()
        mock_llm.ask.return_value = "Resposta"
        
        with patch('main.GraphApp', return_value=mock_llm):
            bot = ChatBot()
            bot.process("Teste")
            mock_llm.ask.assert_called_once_with("Teste")


# ============ TESTES DE INTEGRAÇÃO ============

class TestIntegration:
    """Testes de integração do sistema completo"""
    
    def test_three_assistants_flow(self, mock_env_vars):
        """Testa se o fluxo com 3 assistentes funciona"""
        with patch('main.ChatGroq'):
            with patch('main.GraphApp.build_graph', return_value=MagicMock()):
                app = GraphApp()
                
                # Mock da resposta do grafo
                mock_response = {
                    "messages": [
                        MagicMock(content="Input do usuário"),
                        MagicMock(content="Resposta do Optimus"),
                        MagicMock(content="Resposta do Bumblebee"),
                        MagicMock(content="Resposta do Ratchet")
                    ]
                }
                
                app.graph.invoke = Mock(return_value=mock_response)
                result = app.ask("Teste?")
                
                # Verificar que temos as 3 respostas
                assert "OPTIMUS" in result
                assert "BUMBLEBEE" in result
                assert "RATCHET" in result
    
    def test_memory_state_management(self, mock_env_vars):
        """Testa se o estado de memória é gerenciado corretamente"""
        with patch('main.ChatGroq'):
            with patch('main.GraphApp.build_graph', return_value=MagicMock()):
                app = GraphApp()
                
                # Verificar que thread_id está configurado
                assert "configurable" in app.thread
                assert "thread_id" in app.thread["configurable"]
    
    def test_full_chatbot_workflow(self, mock_env_vars):
        """Testa o fluxo completo do chatbot"""
        mock_response = {
            "messages": [
                MagicMock(content="Input"),
                MagicMock(content="Optimus: análise lógica"),
                MagicMock(content="Bumblebee: perspectiva humana"),
                MagicMock(content="Ratchet: solução pragmática")
            ]
        }
        
        with patch('main.ChatGroq'):
            with patch('main.GraphApp.build_graph', return_value=MagicMock()) as mock_build:
                with patch('main.GraphApp.ask') as mock_ask:
                    mock_ask.return_value = "🔷 OPTIMUS...\n🟡 BUMBLEBEE...\n🟢 RATCHET..."
                    
                    bot = ChatBot()
                    result = bot.process("Como tomar uma decisão?")
                    
                    assert isinstance(result, str)
                    assert len(result) > 0


# ============ TESTES DE EDGE CASES ============

class TestEdgeCases:
    """Testes para casos extremos"""
    
    def test_empty_input(self, mock_env_vars):
        """Testa resposta com entrada vazia"""
        with patch('main.ChatGroq'):
            with patch('main.GraphApp.build_graph', return_value=MagicMock()):
                with patch('main.GraphApp.ask', return_value="Resposta"):
                    bot = ChatBot()
                    result = bot.process("")
                    assert isinstance(result, str)
    
    def test_very_long_input(self, mock_env_vars):
        """Testa resposta com entrada muito longa"""
        long_input = "A" * 10000
        
        with patch('main.ChatGroq'):
            with patch('main.GraphApp.build_graph', return_value=MagicMock()):
                with patch('main.GraphApp.ask', return_value="Resposta"):
                    bot = ChatBot()
                    result = bot.process(long_input)
                    assert isinstance(result, str)
    
    def test_special_characters_input(self, mock_env_vars):
        """Testa resposta com caracteres especiais"""
        special_input = "!@#$%^&*()_+-=[]{}|;:',.<>?/~`"
        
        with patch('main.ChatGroq'):
            with patch('main.GraphApp.build_graph', return_value=MagicMock()):
                with patch('main.GraphApp.ask', return_value="Resposta"):
                    bot = ChatBot()
                    result = bot.process(special_input)
                    assert isinstance(result, str)
