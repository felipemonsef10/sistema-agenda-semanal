from io import BytesIO

from flask import Blueprint, flash, redirect, render_template, request, send_file, url_for
from flask_login import current_user, login_required

from projetoagenda import db
from projetoagenda.models import ATIVIDADES_POR_PERIODO, TIPOS_ATIVIDADE, Atividade, DiaAgenda
from projetoagenda.pdf import gerar_pdf_agenda, nome_do_arquivo
from projetoagenda.semana import NOMES_DIAS, dias_da_semana, texto_da_semana

bp = Blueprint("supervisor", __name__, url_prefix="/agenda")


@bp.before_request
@login_required
def somente_supervisores():
    # O before_request roda antes de todas as rotas deste arquivo.
    # Assim não é preciso repetir o login_required e a checagem em cada rota.
    if current_user.is_admin:
        return redirect(url_for("admin.painel"))


@bp.route("/", methods=["GET", "POST"])
def agenda():
    dias = dias_da_semana()

    if request.method == "POST":
        if salvar_agenda(dias):
            flash("Agenda salva com sucesso!", "success")
        else:
            flash("Preencha a cidade da manhã e da tarde de todos os dias.", "danger")
        return redirect(url_for("supervisor.agenda"))

    return render_template(
        "supervisor/agenda.html",
        dias=dias,
        nomes_dias=NOMES_DIAS,
        agenda=current_user.agenda_da_semana(dias),
        tipos=TIPOS_ATIVIDADE,
        linhas=range(ATIVIDADES_POR_PERIODO),
        semana=texto_da_semana(dias),
    )


@bp.route("/pdf")
def baixar_pdf():
    dias = dias_da_semana()
    agenda = current_user.agenda_da_semana(dias)
    if not agenda:
        flash("Preencha e salve a agenda antes de baixar o PDF.", "warning")
        return redirect(url_for("supervisor.agenda"))

    pdf = gerar_pdf_agenda(current_user, agenda)
    return send_file(
        BytesIO(pdf),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=nome_do_arquivo(current_user, dias),
    )


def salvar_agenda(dias):
    """Lê o formulário e grava a agenda da semana. Retorna False se faltar alguma cidade."""
    cidades_manha = [c.strip().title() for c in request.form.getlist("cidade_manha")]
    cidades_tarde = [c.strip().title() for c in request.form.getlist("cidade_tarde")]
    if len(cidades_manha) != 5 or len(cidades_tarde) != 5 or "" in cidades_manha + cidades_tarde:
        return False

    # Para editar, é mais simples apagar a agenda antiga da semana e gravar de novo.
    for dia_antigo in current_user.agenda_da_semana(dias):
        db.session.delete(dia_antigo)

    for i, data in enumerate(dias):
        dia = DiaAgenda(
            usuario_id=current_user.id,
            data=data,
            cidade_manha=cidades_manha[i],
            cidade_tarde=cidades_tarde[i],
        )
        for periodo in ["manha", "tarde"]:
            tipos = request.form.getlist(f"tipo_{periodo}_{i}")
            descricoes = request.form.getlist(f"descricao_{periodo}_{i}")
            for n in range(ATIVIDADES_POR_PERIODO):
                tipo = tipos[n] if n < len(tipos) else ""
                descricao = descricoes[n].strip() if n < len(descricoes) else ""
                if tipo not in TIPOS_ATIVIDADE:
                    tipo = ""
                dia.atividades.append(Atividade(periodo=periodo, tipo=tipo, descricao=descricao))
        db.session.add(dia)

    db.session.commit()
    return True
