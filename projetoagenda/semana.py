from datetime import date, timedelta

NOMES_DIAS = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta"]


def dias_da_semana(hoje=None):
    """Retorna as datas de segunda a sexta da semana que deve ser preenchida.

    Até quarta-feira, é a semana atual. De quinta em diante, já é a semana
    seguinte, para o supervisor planejar com antecedência.
    """
    hoje = hoje or date.today()
    segunda = hoje - timedelta(days=hoje.weekday())
    if hoje.weekday() >= 3:  # 3 = quinta-feira
        segunda += timedelta(days=7)
    return [segunda + timedelta(days=i) for i in range(5)]


def texto_da_semana(dias):
    """Ex.: '14/12/2026 a 18/12/2026'."""
    return f"{dias[0]:%d/%m/%Y} a {dias[-1]:%d/%m/%Y}"
