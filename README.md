# Sistema de Agenda Semanal

> Aplicação web em Flask para supervisores comerciais montarem a agenda da semana (cidades e atividades de manhã e de tarde) e a gestão baixar todas as agendas em PDF padronizado.

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white) ![Flask](https://img.shields.io/badge/Flask-000000?logo=flask&logoColor=white) ![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-D71F00?logo=sqlalchemy&logoColor=white) ![ReportLab](https://img.shields.io/badge/ReportLab-PDF-blue)

## Problema

As agendas semanais dos supervisores eram montadas em planilhas e enviadas uma a uma. O sistema centraliza o preenchimento e gera os PDFs no mesmo layout que a empresa já usava.

## Funcionalidades

- Login com senha criptografada (Flask-Login + Flask-Bcrypt)
- Dois perfis: **supervisor** (preenche e baixa a própria agenda) e **administrador**
- Cadastro de usuários e regiões pelo administrador
- Agenda por dia da semana com cidade e até 4 atividades por período
- Geração de PDF com ReportLab, reproduzindo o modelo da empresa
- Download de todas as agendas da semana de uma vez pelo administrador

## Rotas principais

| Rota | Perfil | O que faz |
|---|---|---|
| `/login` | todos | Acesso ao sistema |
| `/supervisor/agenda` | supervisor | Preencher a agenda da semana |
| `/supervisor/agenda/baixar` | supervisor | Baixar a própria agenda em PDF |
| `/adm` | administrador | Painel com as agendas enviadas |
| `/adm/agendas/baixar` | administrador | Baixar todas as agendas da semana |
| `/adm/usuarios`, `/adm/regioes` | administrador | Cadastros |

## Modelo de dados

`Usuario` (nome, e-mail, função, perfil admin) → pertence a uma `Regiao` e tem várias `Agenda` (data, cidade e atividades de manhã e tarde, semana de referência). Banco SQLite via Flask-SQLAlchemy.

## Como rodar

```bash
uv sync                      # ou: pip install -r requirements.txt
export SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(16))")
uv run python app.py
```

## Estrutura

```
├── app.py
└── projetoagenda/
    ├── __init__.py   # Configuração do Flask, banco e login
    ├── models.py     # Usuario, Regiao, Agenda
    ├── forms.py      # Formulários (Flask-WTF)
    ├── routes.py     # Rotas de supervisor e administrador
    ├── utils.py      # Datas da semana e geração do PDF
    └── templates/
```
