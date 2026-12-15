import zipfile
from io import BytesIO

from conftest import criar_usuario, dados_da_agenda, fazer_login

from projetoagenda import db
from projetoagenda.models import Regiao, Usuario


def test_admin_cadastra_supervisor(cliente, admin):
    cliente.post("/admin/usuarios/novo", data={
        "nome": "Maria Souza",
        "email": "maria@teste.com",
        "senha": "senha123",
        "funcao": "Supervisor Comercial",
        "regiao_id": 0,
    })
    assert Usuario.query.filter_by(email="maria@teste.com").first() is not None


def test_nao_cadastra_email_repetido(cliente, admin):
    resposta = cliente.post("/admin/usuarios/novo", data={
        "nome": "Outro Admin",
        "email": "admin@teste.com",
        "senha": "senha123",
        "funcao": "Admin",
        "regiao_id": 0,
    })
    assert "Este e-mail já está cadastrado" in resposta.text


def test_nao_exclui_regiao_com_usuarios(cliente, admin):
    regiao = Regiao(nome="Triângulo", area="MGCL")
    admin.regiao = regiao
    db.session.commit()

    cliente.post(f"/admin/regioes/{regiao.id}/excluir")
    assert db.session.get(Regiao, regiao.id) is not None


def test_zip_tem_o_pdf_de_quem_enviou(cliente, supervisor):
    cliente.post("/agenda/", data=dados_da_agenda())  # o supervisor envia a agenda
    cliente.get("/logout")

    criar_usuario("adm@teste.com", "Admin")
    fazer_login(cliente, "adm@teste.com")
    resposta = cliente.get("/admin/agendas/zip")

    arquivos = zipfile.ZipFile(BytesIO(resposta.data)).namelist()
    assert len(arquivos) == 1
    assert arquivos[0].endswith(".pdf")


def test_comando_criar_admin(app):
    terminal = app.test_cli_runner()
    resultado = terminal.invoke(args=["criar-admin"], input="Ana Lima\nana@teste.com\nsenha123\nsenha123\n")

    assert "Administrador Ana Lima criado" in resultado.output
    assert Usuario.query.filter_by(email="ana@teste.com").first().is_admin
