import os

from dotenv import load_dotenv
from flask import Flask, render_template
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()


def criar_app(config=None):
    load_dotenv()  # lê as variáveis do arquivo .env, se ele existir

    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "troque-esta-chave")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL", "sqlite:///agenda.db")
    if config:
        app.config.update(config)  # usado pelos testes

    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Faça login para continuar."
    login_manager.login_message_category = "warning"

    from projetoagenda import comandos
    from projetoagenda.rotas import admin, auth, supervisor

    app.register_blueprint(auth.bp)
    app.register_blueprint(supervisor.bp)
    app.register_blueprint(admin.bp)
    app.cli.add_command(comandos.criar_admin)

    @app.errorhandler(404)
    def pagina_nao_encontrada(erro):
        return render_template("404.html"), 404

    with app.app_context():
        db.create_all()

    return app
