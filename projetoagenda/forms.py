from flask_wtf import FlaskForm
from wtforms import BooleanField, EmailField, PasswordField, SelectField, StringField
from wtforms.validators import DataRequired, Email, Length, Optional

from projetoagenda.models import AREAS, FUNCOES


class LoginForm(FlaskForm):
    email = EmailField("E-mail", validators=[DataRequired(), Email()])
    senha = PasswordField("Senha", validators=[DataRequired()])
    lembrar = BooleanField("Lembrar de mim")


class UsuarioForm(FlaskForm):
    nome = StringField("Nome completo", validators=[DataRequired(), Length(max=100)])
    email = EmailField("E-mail", validators=[DataRequired(), Email()])
    senha = PasswordField("Senha", validators=[DataRequired(), Length(min=6, max=50)])
    funcao = SelectField("Função", choices=FUNCOES)
    # As opções de região vêm do banco, por isso são preenchidas na rota.
    # O valor 0 significa "sem região".
    regiao_id = SelectField("Região", coerce=int)


class EditarUsuarioForm(UsuarioForm):
    # Na edição, a senha é opcional: em branco, mantém a atual.
    senha = PasswordField(
        "Nova senha",
        validators=[Optional(), Length(min=6, max=50)],
        description="Deixe em branco para manter a senha atual.",
    )


class RegiaoForm(FlaskForm):
    nome = StringField("Nome da região", validators=[DataRequired(), Length(max=60)])
    area = SelectField("Área", choices=AREAS)
