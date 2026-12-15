from datetime import date

from projetoagenda.semana import dias_da_semana


def test_segunda_feira_usa_a_semana_atual():
    dias = dias_da_semana(date(2026, 12, 14))  # segunda
    assert dias[0] == date(2026, 12, 14)
    assert dias[-1] == date(2026, 12, 18)


def test_quinta_feira_ja_usa_a_semana_seguinte():
    dias = dias_da_semana(date(2026, 12, 17))  # quinta
    assert dias[0] == date(2026, 12, 21)


def test_domingo_usa_a_semana_seguinte():
    dias = dias_da_semana(date(2026, 12, 20))  # domingo
    assert dias[0] == date(2026, 12, 21)
