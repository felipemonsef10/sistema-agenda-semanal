from html import escape
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from projetoagenda.semana import NOMES_DIAS, texto_da_semana

AZUL = colors.HexColor("#2F75B5")
CINZA = colors.HexColor("#F2F2F2")
AMARELO = colors.HexColor("#FFD966")

# Colunas: data, dia, seq, atividade, descrição (manhã) e seq, atividade, descrição (tarde)
LARGURAS = [2.2 * cm, 1.8 * cm, 0.8 * cm, 2.6 * cm, 7.95 * cm, 0.8 * cm, 2.6 * cm, 7.95 * cm]


def nome_do_arquivo(usuario, dias):
    return f"agenda_{usuario.nome.replace(' ', '_')}_{dias[0]:%d-%m-%Y}.pdf"


def gerar_pdf_agenda(usuario, dias_agenda):
    """Monta o PDF da agenda semanal e devolve o conteúdo do arquivo (bytes)."""
    estilo_texto = getSampleStyleSheet()["BodyText"]
    estilo_texto.fontSize = 8
    estilo_texto.leading = 9

    linhas = [["DATA", "DIA", "MANHÃ", "", "", "TARDE", "", ""]]
    estilos = [
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (3, -1), "CENTER"),
        ("ALIGN", (5, 0), (6, -1), "CENTER"),
        ("SPAN", (2, 0), (4, 0)),
        ("SPAN", (5, 0), (7, 0)),
        ("BACKGROUND", (0, 0), (-1, 0), CINZA),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ]

    for dia in dias_agenda:
        inicio = len(linhas)
        linhas.append([
            f"{dia.data:%d/%m/%Y}",
            NOMES_DIAS[dia.data.weekday()],
            f"Cidade: {dia.cidade_manha}", "", "",
            f"Cidade: {dia.cidade_tarde}", "", "",
        ])

        manha = dia.atividades_do_periodo("manha")
        tarde = dia.atividades_do_periodo("tarde")
        for numero, (am, at) in enumerate(zip(manha, tarde), start=1):
            linhas.append([
                "", "",
                numero, am.tipo, Paragraph(escape(am.descricao), estilo_texto),
                numero, at.tipo, Paragraph(escape(at.descricao), estilo_texto),
            ])

        fim = len(linhas) - 1
        estilos += [
            ("SPAN", (0, inicio), (0, fim)),  # a data ocupa todas as linhas do dia
            ("SPAN", (1, inicio), (1, fim)),
            ("SPAN", (2, inicio), (4, inicio)),  # cidade da manhã
            ("SPAN", (5, inicio), (7, inicio)),  # cidade da tarde
            ("BACKGROUND", (0, inicio), (1, fim), CINZA),
            ("BACKGROUND", (2, inicio), (-1, inicio), AMARELO),
            ("FONTNAME", (0, inicio), (-1, inicio), "Helvetica-Bold"),
            ("LINEABOVE", (0, inicio), (-1, inicio), 1.5, colors.black),
        ]

    tabela = Table(linhas, colWidths=LARGURAS, repeatRows=1)
    tabela.setStyle(TableStyle(estilos))

    titulo = Table([["AGENDA DE PLANEJAMENTO SEMANAL DE ATIVIDADES"]], colWidths=[sum(LARGURAS)])
    titulo.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), AZUL),
        ("TEXTCOLOR", (0, 0), (-1, -1), colors.white),
        ("FONTNAME", (0, 0), (-1, -1), "Helvetica-Bold"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
    ]))

    datas = [dia.data for dia in dias_agenda]
    cabecalho = Paragraph(
        f"<b>Supervisor:</b> {escape(usuario.nome)} &nbsp;&nbsp; "
        f"<b>Semana:</b> {texto_da_semana(datas)}"
    )

    arquivo = BytesIO()
    documento = SimpleDocTemplate(
        arquivo,
        pagesize=landscape(A4),
        leftMargin=1.5 * cm, rightMargin=1.5 * cm, topMargin=1 * cm, bottomMargin=1 * cm,
        title=f"Agenda - {usuario.nome}",
    )
    documento.build([titulo, Spacer(1, 6), cabecalho, Spacer(1, 8), tabela])
    return arquivo.getvalue()
