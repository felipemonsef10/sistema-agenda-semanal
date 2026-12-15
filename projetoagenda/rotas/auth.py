from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import current_user, login_required, login_user, logout_user

from projetoagenda.forms import LoginForm
from projetoagenda.models import Usuario

bp = Blueprint("auth", __name__)


def pagina_inicial():
    """Cada tipo de usuário tem sua própria página inicial."""
    if current_user.is_admin:
        return redirect(url_for("admin.painel"))
    return redirect(url_for("supervisor.agenda"))


@bp.route("/")
@login_required
def inicio():
    return pagina_inicial()


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return pagina_inicial()

    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        usuario = Usuario.query.filter_by(email=email).first()
        if usuario and usuario.senha_correta(form.senha.data):
            login_user(usuario, remember=form.lembrar.data)
            return pagina_inicial()
        flash("E-mail ou senha incorretos.", "danger")

    return render_template("login.html", form=form)


@bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Você saiu do sistema.", "info")
    return redirect(url_for("auth.login"))
