from conftest import criar_usuario, fazer_login


def test_login_correto_leva_para_a_agenda(cliente):
    criar_usuario("joao@teste.com", "Supervisor Trade")
    resposta = fazer_login(cliente, "joao@teste.com")
    assert resposta.headers["Location"] == "/agenda/"


def test_login_com_senha_errada(cliente):
    criar_usuario("joao@teste.com", "Supervisor Trade")
    resposta = cliente.post("/login", data={"email": "joao@teste.com", "senha": "errada"})
    assert "E-mail ou senha incorretos" in resposta.text


def test_sem_login_vai_para_a_tela_de_login(cliente):
    resposta = cliente.get("/agenda/")
    assert "/login" in resposta.headers["Location"]


def test_supervisor_nao_acessa_a_area_do_admin(cliente, supervisor):
    resposta = cliente.get("/admin/usuarios")
    assert resposta.headers["Location"] == "/agenda/"
