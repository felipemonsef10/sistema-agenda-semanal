# Sistema de Agenda Semanal

Sistema web para os supervisores enviarem a agenda da semana e para o administrador
juntar todas em PDF, sem planilhas no Excel nem envio por WhatsApp.

## O que cada usuário faz

**Supervisor**
- Preenche a agenda de segunda a sexta: cidade da manhã e da tarde e até 4 atividades por período.
- Pode editar a agenda quantas vezes quiser.
- Baixa a própria agenda em PDF.

**Admin**
- Vê quem já enviou a agenda da semana e quem está pendente.
- Abre a agenda de cada supervisor e baixa o PDF dela.
- Baixa um `.zip` com o PDF de todas as agendas enviadas.
- Cadastra usuários e regiões.

**Qual semana?** Até quarta-feira, a agenda é da semana atual. De quinta em diante,
já é a da semana seguinte, para o supervisor planejar com antecedência.

## Como rodar

Precisa do [uv](https://docs.astral.sh/uv/) instalado.

```bash
uv sync                  # instala as dependências
cp .env.example .env     # depois troque a SECRET_KEY no .env
uv run flask criar-admin # cria o primeiro administrador
uv run flask run         # abre em http://localhost:5000
```

Os outros usuários são cadastrados pelo admin, na tela **Usuários**.

## Publicar no PythonAnywhere

Troque `SEU_USUARIO` pelo seu usuário do PythonAnywhere em todos os comandos.

**1. No console Bash do PythonAnywhere** (aba *Consoles* → *Bash*):

```bash
git clone https://github.com/felipemonsef10/sistema-agenda-semanal.git
cd sistema-agenda-semanal
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# cria o .env com uma chave secreta aleatória
echo "SECRET_KEY=$(python -c 'import secrets; print(secrets.token_hex(32))')" > .env

flask --app app criar-admin
```

**2. Na aba *Web*:**

1. *Add a new web app* → *Manual configuration* → *Python 3.13*.
2. Em *Virtualenv*, coloque: `/home/SEU_USUARIO/sistema-agenda-semanal/.venv`
3. Em *Static files*, adicione: URL `/static/` → Directory `/home/SEU_USUARIO/sistema-agenda-semanal/projetoagenda/static`
4. Ative *Force HTTPS*.
5. Clique no link do *WSGI configuration file*, apague tudo e cole:

   ```python
   import sys

   caminho = "/home/SEU_USUARIO/sistema-agenda-semanal"
   if caminho not in sys.path:
       sys.path.insert(0, caminho)

   from app import app as application
   ```

6. Clique em *Reload*. O site fica em `https://SEU_USUARIO.pythonanywhere.com`.

**Para atualizar o site depois:** no console, `cd sistema-agenda-semanal && git pull`,
depois `source .venv/bin/activate && pip install -r requirements.txt` (se mudaram as
dependências) e *Reload* na aba *Web*.

> No plano gratuito, o site para depois de 3 meses se você não clicar em
> *"Run until 3 months from today"* na aba *Web*. O PythonAnywhere avisa por e-mail antes.

## Testes

```bash
uv run pytest
```

## Estrutura

```
app.py                  ponto de entrada (cria o app)
projetoagenda/
  __init__.py           cria o app Flask e registra as rotas
  models.py             tabelas: Usuario, Regiao, DiaAgenda, Atividade
  forms.py              formulários de login, usuário e região
  semana.py             calcula a semana que deve ser preenchida
  pdf.py                gera o PDF da agenda
  comandos.py           comando "flask criar-admin"
  rotas/
    auth.py             login e logout
    supervisor.py       preencher a agenda e baixar o PDF
    admin.py            painel, agendas, zip, usuários e regiões
  templates/            páginas HTML (Bootstrap 5)
  static/               CSS e JavaScript
tests/                  testes automatizados (pytest)
```

## Tecnologias

Flask, Flask-SQLAlchemy (SQLite), Flask-Login, Flask-WTF, ReportLab e Bootstrap 5.
