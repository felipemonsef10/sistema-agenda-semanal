from conftest import dados_da_agenda

from projetoagenda.models import DiaAgenda
from projetoagenda.semana import dias_da_semana


def test_salvar_agenda(cliente, supervisor):
    cliente.post("/agenda/", data=dados_da_agenda())

    agenda = supervisor.agenda_da_semana(dias_da_semana())
    assert len(agenda) == 5
    assert agenda[0].cidade_manha == "Uberlândia"
    assert agenda[0].atividades_do_periodo("manha")[0].tipo == "Visita"


def test_editar_agenda_substitui_a_anterior(cliente, supervisor):
    cliente.post("/agenda/", data=dados_da_agenda("Uberlândia"))
    cliente.post("/agenda/", data=dados_da_agenda("Araguari"))

    assert DiaAgenda.query.count() == 5  # não duplicou
    assert supervisor.agenda_da_semana(dias_da_semana())[0].cidade_manha == "Araguari"


def test_agenda_sem_cidade_nao_e_salva(cliente, supervisor):
    dados = dados_da_agenda()
    dados["cidade_tarde"] = ["", "", "", "", ""]
    cliente.post("/agenda/", data=dados)

    assert DiaAgenda.query.count() == 0


def test_baixar_pdf(cliente, supervisor):
    cliente.post("/agenda/", data=dados_da_agenda())
    resposta = cliente.get("/agenda/pdf")

    assert resposta.mimetype == "application/pdf"
    assert resposta.data.startswith(b"%PDF")
