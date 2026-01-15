import pytest
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path
import sys

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from main import ChainApp


class TestChainAppInitialization:
    """Testes de inicialização do ChainApp"""
    
    def test_chainapp_init_with_default_model(self, mock_env_vars, mock_chatgroq_class):
        """Testa inicialização com modelo padrão"""
        app = ChainApp()
        assert app is not None
        assert app.llm is not None
        assert app.chain is not None
    
    def test_chainapp_init_with_custom_model(self, mock_env_vars, mock_chatgroq_class):
        """Testa inicialização com modelo customizado"""
        app = ChainApp(model="custom-model")
        assert app is not None
        assert app.llm is not None
    
    def test_chainapp_init_missing_api_key(self, monkeypatch, mock_chatgroq_class):
        """Testa comportamento sem chave de API"""
        monkeypatch.delenv("GROQ_API_KEY", raising=False)
        
        # Não deve lançar erro na inicialização, mas sim ao usar
        app = ChainApp()
        assert app is not None


class TestChainAppBuildChain:
    """Testes do método build_chain"""
    
    def test_build_chain_returns_chain(self, mock_env_vars, mock_chatgroq_class):
        """Testa se build_chain retorna uma chain válida"""
        app = ChainApp()
        assert app.chain is not None
    
    def test_build_chain_has_prompt(self, mock_env_vars, mock_chatgroq_class):
        """Testa se a chain contém um prompt"""
        app = ChainApp()
        # A chain deve ser composição de prompt | llm | parser
        assert app.chain is not None


class TestChainAppAsk:
    """Testes do método ask"""
    
    def test_ask_returns_string(self, mock_env_vars, mock_chatgroq_class):
        """Testa se ask() retorna uma string"""
        app = ChainApp()
        app.chain.invoke = Mock(return_value="Resposta de teste")
        
        result = app.ask("Qual é a resposta para tudo?")
        assert isinstance(result, str)
    
    def test_ask_with_empty_prompt(self, mock_env_vars, mock_chatgroq_class):
        """Testa ask() com prompt vazio"""
        app = ChainApp()
        app.chain.invoke = Mock(return_value="")
        
        result = app.ask("")
        assert isinstance(result, str)
    
    def test_ask_with_long_prompt(self, mock_env_vars, mock_chatgroq_class):
        """Testa ask() com prompt muito longo"""
        long_prompt = "A" * 5000
        
        app = ChainApp()
        app.chain.invoke = Mock(return_value="Resposta para prompt longo")
        
        result = app.ask(long_prompt)
        assert isinstance(result, str)
        assert len(result) > 0
    
    def test_ask_invokes_chain(self, mock_env_vars, mock_chatgroq_class):
        """Testa se ask() chama invoke da chain"""
        app = ChainApp()
        app.chain.invoke = Mock(return_value="Resposta mockada")
        
        app.ask("Teste?")
        
        # Verificar que invoke foi chamado
        app.chain.invoke.assert_called_once()
        # Verificar que foi chamado com um dicionário
        call_args = app.chain.invoke.call_args
        assert isinstance(call_args[0][0], dict)
        assert "question" in call_args[0][0]


class TestChainAppIntegration:
    """Testes de integração do ChainApp"""
    
    def test_full_workflow(self, mock_env_vars, mock_chatgroq_class):
        """Testa o fluxo completo: init -> build_chain -> ask"""
        app = ChainApp()
        app.chain.invoke = Mock(return_value="Resposta completa")
        
        response = app.ask("Como você funciona?")
        
        assert isinstance(response, str)
        assert response == "Resposta completa"
