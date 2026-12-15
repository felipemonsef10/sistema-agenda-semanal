from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from projetoagenda import db, login_manager

FUNCOES = ["Supervisor Trade", "Supervisor Comercial", "Gerente Comercial", "Admin"]
AREAS = ["MGCL", "MGCO", "INTSP"]
TIPOS_ATIVIDADE = ["Visita", "Rota", "Acompanhamento", "Outros"]
ATIVIDADES_POR_PERIODO = 4


class Regiao(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(60), nullable=False)
    area = db.Column(db.String(10), nullable=False)

    usuarios = db.relationship("Usuario", back_populates="regiao")


class Usuario(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False, unique=True)
    senha_hash = db.Column(db.String(255), nullable=False)
    funcao = db.Column(db.String(30), nullable=False)
    regiao_id = db.Column(db.Integer, db.ForeignKey("regiao.id"))

    regiao = db.relationship("Regiao", back_populates="usuarios")
    dias = db.relationship("DiaAgenda", cascade="all, delete-orphan")

    @property
    def is_admin(self):
        return self.funcao == "Admin"

    def definir_senha(self, senha):
        self.senha_hash = generate_password_hash(senha)

    def senha_correta(self, senha):
        return check_password_hash(self.senha_hash, senha)

    def agenda_da_semana(self, dias):
        """Retorna os dias da agenda do usuário entre a primeira e a última data de `dias`."""
        return (
            DiaAgenda.query.filter_by(usuario_id=self.id)
            .filter(DiaAgenda.data.between(dias[0], dias[-1]))
            .order_by(DiaAgenda.data)
            .all()
        )


class DiaAgenda(db.Model):
    """Um dia da agenda de um supervisor: as cidades e as atividades da manhã e da tarde."""

    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    data = db.Column(db.Date, nullable=False)
    cidade_manha = db.Column(db.String(60), nullable=False)
    cidade_tarde = db.Column(db.String(60), nullable=False)

    atividades = db.relationship(
        "Atividade", cascade="all, delete-orphan", order_by="Atividade.id"
    )

    def atividades_do_periodo(self, periodo):
        return [a for a in self.atividades if a.periodo == periodo]


class Atividade(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    dia_id = db.Column(db.Integer, db.ForeignKey("dia_agenda.id"), nullable=False)
    periodo = db.Column(db.String(5), nullable=False)  # "manha" ou "tarde"
    tipo = db.Column(db.String(20), nullable=False, default="")
    descricao = db.Column(db.String(200), nullable=False, default="")


@login_manager.user_loader
def carregar_usuario(id_usuario):
    return db.session.get(Usuario, int(id_usuario))
