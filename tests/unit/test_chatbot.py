import pytest
from unittest.mock import Mock
from pathlib import Path
import sys

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from main import ChatBot


class TestChatBotInitialization:
    """Testes de inicialização do ChatBot"""
    
    def test_chatbot_init_creates_instance(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa criação de instância do ChatBot"""
        bot = ChatBot()
        assert bot is not None
        assert bot.graph_app is not None
    
    def test_chatbot_init_with_custom_model(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa inicialização com modelo customizado"""
        bot = ChatBot(model="custom-model")
        assert bot is not None
    
    def test_chatbot_has_graph_app(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa se ChatBot possui instância de GraphApp"""
        bot = ChatBot()
        assert hasattr(bot, 'graph_app')
        assert bot.graph_app is not None


class TestChatBotProcess:
    """Testes do método process"""
    
    def test_process_returns_string(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa se process() retorna uma string"""
        bot = ChatBot()
        bot.graph_app.ask = Mock(return_value="Resposta do chatbot")
        
        result = bot.process("Olá, como você está?")
        
        assert isinstance(result, str)
    
    def test_process_delegates_to_graph_app(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa se process() delega para GraphApp.ask()"""
        bot = ChatBot()
        bot.graph_app.ask = Mock(return_value="Resposta mockada")
        
        result = bot.process("Pergunta?")
        
        # Verificar que ask foi chamado
        bot.graph_app.ask.assert_called_once()
        # Verificar que foi chamado com a pergunta correta
        bot.graph_app.ask.assert_called_with("Pergunta?")
    
    def test_process_returns_graph_app_response(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa se process() retorna exatamente a resposta do GraphApp"""
        bot = ChatBot()
        expected_response = "Resposta esperada dos 3 assistentes"
        bot.graph_app.ask = Mock(return_value=expected_response)
        
        result = bot.process("Teste?")
        
        assert result == expected_response
    
    def test_process_with_empty_input(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa process() com input vazio"""
        bot = ChatBot()
        bot.graph_app.ask = Mock(return_value="")
        
        result = bot.process("")
        
        assert isinstance(result, str)
    
    def test_process_with_special_characters(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa process() com caracteres especiais"""
        bot = ChatBot()
        bot.graph_app.ask = Mock(return_value="Processado")
        
        special_input = "Teste com ñ, é, ç, @, #, $, %, &, emoji: 🚀"
        bot.process(special_input)
        
        # Verificar que foi passado corretamente
        bot.graph_app.ask.assert_called_with(special_input)
    
    def test_process_preserves_whitespace(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa se process() preserva espaçamento"""
        bot = ChatBot()
        bot.graph_app.ask = Mock(return_value="Resposta")
        
        input_with_spaces = "  Pergunta com   espaços  "
        bot.process(input_with_spaces)
        
        # Deve passar exatamente como foi recebido
        bot.graph_app.ask.assert_called_with(input_with_spaces)


class TestChatBotMultipleCalls:
    """Testes com múltiplas chamadas consecutivas"""
    
    def test_multiple_process_calls(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa múltiplas chamadas ao process()"""
        bot = ChatBot()
        bot.graph_app.ask = Mock(return_value="Resposta")
        
        responses = []
        questions = [
            "Primeira pergunta?",
            "Segunda pergunta?",
            "Terceira pergunta?"
        ]
        
        for q in questions:
            response = bot.process(q)
            responses.append(response)
        
        # Todas devem retornar strings
        assert all(isinstance(r, str) for r in responses)
        # ask() deve ser chamado 3 vezes
        assert bot.graph_app.ask.call_count == 3
    
    def test_process_calls_use_same_graph_app_instance(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa se todas as chamadas usam a mesma instância de GraphApp"""
        bot = ChatBot()
        bot.graph_app.ask = Mock(return_value="Resposta")
        
        first_graph_app = bot.graph_app
        
        bot.process("Pergunta 1?")
        bot.process("Pergunta 2?")
        
        # GraphApp deve ser a mesma instância
        assert bot.graph_app is first_graph_app


class TestChatBotErrorHandling:
    """Testes de tratamento de erros"""
    
    def test_process_handles_graph_app_error(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa comportamento quando GraphApp.ask() falha"""
        bot = ChatBot()
        bot.graph_app.ask = Mock(side_effect=Exception("Erro no GraphApp"))
        
        with pytest.raises(Exception):
            bot.process("Pergunta?")
    
    def test_process_with_none_input(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa process() com None como input"""
        bot = ChatBot()
        bot.graph_app.ask = Mock(return_value="Resposta")
        
        # Pode lançar erro ou lidar graciosamente
        try:
            bot.process(None)
        except (TypeError, AttributeError):
            # É aceitável lançar erro com None
            pass


class TestEdgeCases:
    """Testes de casos extremos"""
    
    def test_very_long_input(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa com input extremamente longo"""
        bot = ChatBot()
        bot.graph_app.ask = Mock(return_value="Resposta")
        
        very_long = "A" * 100000
        bot.process(very_long)
        
        bot.graph_app.ask.assert_called_once()
    
    def test_rapid_consecutive_calls(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa chamadas rápidas consecutivas"""
        bot = ChatBot()
        bot.graph_app.ask = Mock(return_value="Resposta")
        
        # Simular 100 chamadas rápidas
        for i in range(100):
            bot.process(f"Pergunta {i}")
        
        # Todas devem ter sido processadas
        assert bot.graph_app.ask.call_count == 100
    
    def test_unicode_and_emoji_handling(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa manipulação de unicode e emojis"""
        bot = ChatBot()
        bot.graph_app.ask = Mock(return_value="Resposta")
        
        unicode_input = "中文 العربية עברית 한국어 🎯🚀✨🌟"
        bot.process(unicode_input)
        
        bot.graph_app.ask.assert_called_with(unicode_input)
    
    def test_newlines_and_tabs(self, mock_env_vars, mock_chatgroq_class, mock_memory_saver_class, mock_stategraph_class):
        """Testa preservação de newlines e tabs"""
        bot = ChatBot()
        bot.graph_app.ask = Mock(return_value="Resposta")
        
        input_with_whitespace = "Linha 1\n\tLinha 2\n\t\tLinha 3"
        bot.process(input_with_whitespace)
        
        bot.graph_app.ask.assert_called_with(input_with_whitespace)
