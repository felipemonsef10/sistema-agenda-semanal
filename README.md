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
