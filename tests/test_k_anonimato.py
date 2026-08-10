"""Testes de calcular_k_anonimato."""

import pandas as pd
import pytest

from anonimetro.k_anonimato import calcular_k_anonimato


@pytest.fixture
def base_k1() -> pd.DataFrame:
    """Classes de tamanho 3, 2 e 1 → k = 1. Ver test_equivalencia.base_pequena."""
    return pd.DataFrame(
        {
            "idade": [30, 30, 30, 40, 40, 50],
            "sexo": ["M", "M", "M", "F", "F", "M"],
        }
    )


@pytest.fixture
def base_k3() -> pd.DataFrame:
    """Duas classes de tamanho 3 → k = 3, nenhum indivíduo único."""
    return pd.DataFrame(
        {
            "idade": [30, 30, 30, 40, 40, 40],
            "sexo": ["M", "M", "M", "F", "F", "F"],
        }
    )


def test_contagens_basicas(base_k1):
    r = calcular_k_anonimato(base_k1, ["idade", "sexo"], k_alvo=3)

    assert r.total_registros == 6
    assert r.total_classes == 3
    assert r.k_minimo == 1
    assert r.registros_unicos == 1
    assert r.quase_identificadores == ("idade", "sexo")


def test_registros_abaixo_do_alvo_conta_registros_e_nao_classes(base_k1):
    """Distinção que o parecer não pode errar.

    Com k_alvo=3, as classes de tamanho 2 e 1 estão abaixo do limiar. São
    2 CLASSES, mas 3 REGISTROS (2 + 1). O que importa para dimensionar o
    impacto é gente, não grupo.
    """
    r = calcular_k_anonimato(base_k1, ["idade", "sexo"], k_alvo=3)

    assert r.registros_abaixo_do_alvo == 3
    assert r.percentual_abaixo_do_alvo == pytest.approx(50.0)


def test_risco_maximo_e_o_inverso_do_k(base_k1):
    """Com k=1 existe alguém identificável com certeza: risco 1,0."""
    r = calcular_k_anonimato(base_k1, ["idade", "sexo"], k_alvo=5)

    assert r.risco_maximo == pytest.approx(1.0)


def test_risco_medio_e_media_ponderada_por_registro(base_k1):
    """Cálculo conferido na mão.

    Classes de tamanho 3, 2 e 1. Cada registro tem risco 1/|sua classe|:
        3 registros × 1/3 = 1,0
        2 registros × 1/2 = 1,0
        1 registro  × 1/1 = 1,0
    Soma = 3,0 sobre 6 registros → risco médio = 0,5.
    """
    r = calcular_k_anonimato(base_k1, ["idade", "sexo"], k_alvo=5)

    assert r.risco_medio == pytest.approx(0.5)


@pytest.mark.parametrize("fixture", ["base_k1", "base_k3"])
def test_identidade_risco_medio_igual_classes_sobre_registros(fixture, request):
    """Identidade algébrica que serve de conferência independente do cálculo.

    Cada classe de tamanho n contribui com n registros de risco 1/n, ou seja,
    exatamente 1,0 para a soma — qualquer que seja n. Logo:

        soma dos riscos = número de classes
        risco médio     = nº de classes / nº de registros

    Se esta igualdade falhar, o np.average está ponderado errado.
    """
    df = request.getfixturevalue(fixture)
    r = calcular_k_anonimato(df, ["idade", "sexo"])

    assert r.risco_medio == pytest.approx(r.total_classes / r.total_registros)


def test_base_conforme_ao_alvo(base_k3):
    r = calcular_k_anonimato(base_k3, ["idade", "sexo"], k_alvo=3)

    assert r.k_minimo == 3
    assert r.atende_ao_alvo is True
    assert r.registros_unicos == 0
    assert r.registros_abaixo_do_alvo == 0
    assert r.percentual_unicos == pytest.approx(0.0)


def test_base_nao_conforme_ao_alvo(base_k3):
    """Mesma base, limiar mais exigente: a conformidade é relativa à política."""
    r = calcular_k_anonimato(base_k3, ["idade", "sexo"], k_alvo=5)

    assert r.atende_ao_alvo is False
    assert r.registros_abaixo_do_alvo == 6


def test_generalizar_reduz_o_risco_medio():
    """O achado central do projeto, em miniatura.

    Idades 30-39 distintas geram 10 classes unitárias (k=1, risco médio 1,0).
    Generalizadas em faixa única de 10 anos, viram 1 classe de 10 (risco 0,1).
    """
    df = pd.DataFrame({"idade": list(range(30, 40)), "sexo": ["M"] * 10})
    df_generalizado = df.assign(idade=(df["idade"] // 10) * 10)

    antes = calcular_k_anonimato(df, ["idade", "sexo"])
    depois = calcular_k_anonimato(df_generalizado, ["idade", "sexo"])

    assert antes.risco_medio == pytest.approx(1.0)
    assert depois.risco_medio == pytest.approx(0.1)
    assert antes.registros_unicos == 10
    assert depois.registros_unicos == 0


def test_erro_quando_k_alvo_invalido(base_k1):
    with pytest.raises(ValueError, match="k_alvo"):
        calcular_k_anonimato(base_k1, ["idade", "sexo"], k_alvo=0)


def test_resultado_e_imutavel(base_k1):
    """frozen=True: ninguém adultera o resultado depois de medido."""
    r = calcular_k_anonimato(base_k1, ["idade", "sexo"])

    with pytest.raises(Exception):
        r.k_minimo = 99
