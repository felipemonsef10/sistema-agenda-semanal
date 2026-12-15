import click
from flask.cli import with_appcontext

from projetoagenda import db
from projetoagenda.models import Usuario


@click.command("criar-admin")
@with_appcontext
def criar_admin():
    """Cria um administrador pelo terminal: flask criar-admin"""
    nome = click.prompt("Nome")
    email = click.prompt("E-mail").strip().lower()
    senha = click.prompt("Senha", hide_input=True, confirmation_prompt=True)

    if Usuario.query.filter_by(email=email).first():
        click.echo("Já existe um usuário com esse e-mail.")
        return

    admin = Usuario(nome=nome, email=email, funcao="Admin")
    admin.definir_senha(senha)
    db.session.add(admin)
    db.session.commit()
    click.echo(f"Administrador {nome} criado.")
