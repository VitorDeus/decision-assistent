"""
Configuração global de testes com pytest.

Este arquivo contém APENAS fixtures verdadeiramente compartilhadas entre unit tests
e integration tests. Fixtures específicas de um tipo de teste estão em:
- tests/unit/conftest.py: Fixtures para testes unitários
- tests/integration/conftest.py: Fixtures para testes de integração

Organização de dados de teste:
- tests/fixtures/mock_responses.py: Dados mockados reutilizáveis
- tests/fixtures/sample_data.py: Dados de amostra para testes
"""

import pytest
from pathlib import Path
import sys


# ============================================================================
# SETUP: Garantir que src está no path
# ============================================================================

src_path = Path(__file__).parent.parent / "src"
if str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))


# ============================================================================
# FIXTURES VERDADEIRAMENTE COMPARTILHADAS (unit + integration)
# ============================================================================


@pytest.fixture
def mock_env_vars(monkeypatch):
    """
    Mock de variáveis de ambiente necessárias para toda suite.
    
    Usado por: todos os testes (unit e integration).
    Define GROQ_API_KEY para evitar erros de ambiente.
    """
    monkeypatch.setenv("GROQ_API_KEY", "test_key_123_shared_fixture")
    return monkeypatch


# ============================================================================
# CONFIGURAÇÃO DO PYTEST
# ============================================================================


def pytest_configure(config):
    """Configuração inicial do pytest."""
    # Registrar marcadores customizados
    config.addinivalue_line(
        "markers",
        "unit: marca teste como unitário (isola classes/métodos)"
    )
    config.addinivalue_line(
        "markers",
        "integration: marca teste como integração (fluxos completos)"
    )
    config.addinivalue_line(
        "markers",
        "slow: marca testes que podem ser lentos"
    )
    config.addinivalue_line(
        "markers",
        "requires_api: marca testes que necessitam API real (skip em CI)"
    )
