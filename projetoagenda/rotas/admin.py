import zipfile
from io import BytesIO

from flask import Blueprint, abort, flash, redirect, render_template, send_file, url_for
from flask_login import current_user, login_required

from projetoagenda import db
from projetoagenda.forms import EditarUsuarioForm, RegiaoForm, UsuarioForm
from projetoagenda.models import DiaAgenda, Regiao, Usuario
from projetoagenda.pdf import gerar_pdf_agenda, nome_do_arquivo
from projetoagenda.semana import NOMES_DIAS, dias_da_semana, texto_da_semana

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.before_request
@login_required
def somente_admin():
    # Roda antes de todas as rotas deste arquivo: supervisor não entra aqui.
    if not current_user.is_admin:
        return redirect(url_for("supervisor.agenda"))


def buscar_supervisores():
    return Usuario.query.filter(Usuario.funcao != "Admin").order_by(Usuario.nome).all()


# ---------- Agendas ----------

@bp.route("/")
def painel():
    dias = dias_da_semana()
    dias_salvos = DiaAgenda.query.filter(DiaAgenda.data.between(dias[0], dias[-1])).all()
    ids_com_agenda = {dia.usuario_id for dia in dias_salvos}

    return render_template(
        "admin/painel.html",
        supervisores=buscar_supervisores(),
        ids_com_agenda=ids_com_agenda,
        semana=texto_da_semana(dias),
    )


@bp.route("/agendas/<int:id>")
def ver_agenda(id):
    supervisor = db.get_or_404(Usuario, id)
    dias = dias_da_semana()
    return render_template(
        "admin/ver_agenda.html",
        supervisor=supervisor,
        agenda=supervisor.agenda_da_semana(dias),
        nomes_dias=NOMES_DIAS,
        semana=texto_da_semana(dias),
    )


@bp.route("/agendas/<int:id>/pdf")
def baixar_pdf(id):
    supervisor = db.get_or_404(Usuario, id)
    dias = dias_da_semana()
    agenda = supervisor.agenda_da_semana(dias)
    if not agenda:
        abort(404)

    return send_file(
        BytesIO(gerar_pdf_agenda(supervisor, agenda)),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=nome_do_arquivo(supervisor, dias),
    )


@bp.route("/agendas/zip")
def baixar_zip():
    dias = dias_da_semana()
    arquivo_zip = BytesIO()
    total = 0

    with zipfile.ZipFile(arquivo_zip, "w") as zip:
        for supervisor in buscar_supervisores():
            agenda = supervisor.agenda_da_semana(dias)
            if agenda:
                zip.writestr(nome_do_arquivo(supervisor, dias), gerar_pdf_agenda(supervisor, agenda))
                total += 1

    if total == 0:
        flash("Nenhuma agenda foi preenchida nesta semana.", "warning")
        return redirect(url_for("admin.painel"))

    arquivo_zip.seek(0)  # volta para o início antes de enviar
    return send_file(
        arquivo_zip,
        mimetype="application/zip",
        as_attachment=True,
        download_name=f"agendas_{dias[0]:%d-%m-%Y}.zip",
    )


# ---------- Usuários ----------

def opcoes_de_regiao():
    regioes = Regiao.query.order_by(Regiao.nome).all()
    return [(0, "Sem região")] + [(r.id, f"{r.nome} ({r.area})") for r in regioes]


def email_em_uso(email, usuario_id=None):
    outro = Usuario.query.filter_by(email=email).first()
    return outro is not None and outro.id != usuario_id


def salvar_usuario(usuario, form):
    """Copia os dados do formulário para o usuário e grava no banco."""
    usuario.nome = form.nome.data.strip()
    usuario.email = form.email.data.strip().lower()
    usuario.funcao = form.funcao.data
    usuario.regiao_id = form.regiao_id.data or None  # 0 vira "sem região"
    if form.senha.data:
        usuario.definir_senha(form.senha.data)
    db.session.add(usuario)
    db.session.commit()


@bp.route("/usuarios")
def usuarios():
    lista = Usuario.query.order_by(Usuario.nome).all()
    return render_template("admin/usuarios.html", usuarios=lista)


@bp.route("/usuarios/novo", methods=["GET", "POST"])
def novo_usuario():
    form = UsuarioForm()
    form.regiao_id.choices = opcoes_de_regiao()

    if form.validate_on_submit():
        if email_em_uso(form.email.data.strip().lower()):
            form.email.errors.append("Este e-mail já está cadastrado.")
        else:
            salvar_usuario(Usuario(), form)
            flash("Usuário cadastrado!", "success")
            return redirect(url_for("admin.usuarios"))

    return render_template("admin/usuario_form.html", form=form, titulo="Novo usuário")


@bp.route("/usuarios/<int:id>/editar", methods=["GET", "POST"])
def editar_usuario(id):
    usuario = db.get_or_404(Usuario, id)
    form = EditarUsuarioForm(obj=usuario)
    form.regiao_id.choices = opcoes_de_regiao()

    if form.validate_on_submit():
        if email_em_uso(form.email.data.strip().lower(), usuario.id):
            form.email.errors.append("Este e-mail já está cadastrado.")
        else:
            salvar_usuario(usuario, form)
            flash("Usuário atualizado!", "success")
            return redirect(url_for("admin.usuarios"))

    return render_template("admin/usuario_form.html", form=form, titulo=f"Editar {usuario.nome}")


@bp.route("/usuarios/<int:id>/excluir", methods=["POST"])
def excluir_usuario(id):
    usuario = db.get_or_404(Usuario, id)
    if usuario.id == current_user.id:
        flash("Você não pode excluir o seu próprio usuário.", "danger")
    else:
        db.session.delete(usuario)
        db.session.commit()
        flash("Usuário excluído.", "success")
    return redirect(url_for("admin.usuarios"))


# ---------- Regiões ----------

@bp.route("/regioes", methods=["GET", "POST"])
def regioes():
    form = RegiaoForm()
    if form.validate_on_submit():
        db.session.add(Regiao(nome=form.nome.data.strip(), area=form.area.data))
        db.session.commit()
        flash("Região cadastrada!", "success")
        return redirect(url_for("admin.regioes"))

    lista = Regiao.query.order_by(Regiao.nome).all()
    return render_template("admin/regioes.html", regioes=lista, form=form)


@bp.route("/regioes/<int:id>/editar", methods=["GET", "POST"])
def editar_regiao(id):
    regiao = db.get_or_404(Regiao, id)
    form = RegiaoForm(obj=regiao)
    if form.validate_on_submit():
        regiao.nome = form.nome.data.strip()
        regiao.area = form.area.data
        db.session.commit()
        flash("Região atualizada!", "success")
        return redirect(url_for("admin.regioes"))

    return render_template("admin/regiao_form.html", form=form, regiao=regiao)


@bp.route("/regioes/<int:id>/excluir", methods=["POST"])
def excluir_regiao(id):
    regiao = db.get_or_404(Regiao, id)
    if regiao.usuarios:
        flash("Não é possível excluir: há usuários nesta região.", "danger")
    else:
        db.session.delete(regiao)
        db.session.commit()
        flash("Região excluída.", "success")
    return redirect(url_for("admin.regioes"))
