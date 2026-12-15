"""Configurações compartilhadas pelos testes (o pytest lê este arquivo sozinho)."""
import pytest

from projetoagenda import criar_app, db
from projetoagenda.models import Usuario


@pytest.fixture
def app():
    app = criar_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite://",  # banco em memória, some ao fim do teste
        "WTF_CSRF_ENABLED": False,               # nos testes não há token CSRF
    })
    with app.app_context():
        yield app


@pytest.fixture
def cliente(app):
    return app.test_client()  # um "navegador" de mentira


def criar_usuario(email, funcao):
    usuario = Usuario(nome="Usuário Teste", email=email, funcao=funcao)
    usuario.definir_senha("senha123")
    db.session.add(usuario)
    db.session.commit()
    return usuario


def fazer_login(cliente, email):
    return cliente.post("/login", data={"email": email, "senha": "senha123"})


@pytest.fixture
def supervisor(cliente):
    usuario = criar_usuario("supervisor@teste.com", "Supervisor Trade")
    fazer_login(cliente, usuario.email)
    return usuario


@pytest.fixture
def admin(cliente):
    usuario = criar_usuario("admin@teste.com", "Admin")
    fazer_login(cliente, usuario.email)
    return usuario


def dados_da_agenda(cidade="Uberlândia"):
    """Monta os dados que o formulário da agenda envia."""
    dados = {"cidade_manha": [cidade] * 5, "cidade_tarde": [cidade] * 5}
    for i in range(5):
        dados[f"tipo_manha_{i}"] = ["Visita", "", "", ""]
        dados[f"descricao_manha_{i}"] = ["Cliente X", "", "", ""]
        dados[f"tipo_tarde_{i}"] = ["Rota", "", "", ""]
        dados[f"descricao_tarde_{i}"] = ["Centro", "", "", ""]
    return dados
