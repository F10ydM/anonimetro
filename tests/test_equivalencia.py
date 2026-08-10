"""Testes de classes_de_equivalencia.

Princípio destes testes: as bases são minúsculas e o resultado esperado é
calculado NA MÃO, nunca pelo próprio código. Um teste que chama a função para
descobrir o valor esperado não testa nada — apenas confirma que a função
concorda consigo mesma.
"""

import numpy as np
import pandas as pd
import pytest

from anonimetro.equivalencia import classes_de_equivalencia


@pytest.fixture
def base_pequena() -> pd.DataFrame:
    """Seis registros, três classes de equivalência de tamanhos 3, 2 e 1.

    idade  sexo        classe
    -----  ----        ------
    30     M    ┐
    30     M    ├─ (30, M) = 3 registros
    30     M    ┘
    40     F    ┐
    40     F    ┴─ (40, F) = 2 registros
    50     M    ── (50, M) = 1 registro  ← indivíduo unicamente identificável
    """
    return pd.DataFrame(
        {
            "idade": [30, 30, 30, 40, 40, 50],
            "sexo": ["M", "M", "M", "F", "F", "M"],
            "diagnostico": ["gripe", "gripe", "asma", "asma", "gripe", "câncer"],
        }
    )


def test_tamanhos_das_classes(base_pequena):
    classes = classes_de_equivalencia(base_pequena, ["idade", "sexo"])

    assert sorted(classes.to_numpy().tolist()) == [1, 2, 3]
    assert len(classes) == 3


def test_soma_das_classes_preserva_todos_os_registros(base_pequena):
    """Invariante: nenhum registro pode sumir no agrupamento."""
    classes = classes_de_equivalencia(base_pequena, ["idade", "sexo"])

    assert classes.sum() == len(base_pequena)


def test_um_unico_qi_produz_menos_classes(base_pequena):
    """Menos QIs = classes maiores = menos risco. Base do argumento de mitigação."""
    por_dois = classes_de_equivalencia(base_pequena, ["idade", "sexo"])
    por_um = classes_de_equivalencia(base_pequena, ["sexo"])

    assert len(por_um) < len(por_dois)
    assert sorted(por_um.to_numpy().tolist()) == [2, 4]  # F=2, M=4


def test_nan_vira_classe_propria_em_vez_de_sumir():
    """Registro com QI ausente permanece na análise, como exige a prudência.

    Descartá-lo subestimaria o risco: o registro deixaria de aparecer na conta
    em vez de aparecer como o caso frágil que é.
    """
    df = pd.DataFrame({"cep": ["38400", "38400", np.nan], "sexo": ["M", "M", "M"]})

    classes = classes_de_equivalencia(df, ["cep", "sexo"])

    assert classes.sum() == 3
    assert sorted(classes.to_numpy().tolist()) == [1, 2]


def test_erro_quando_qi_nao_existe(base_pequena):
    with pytest.raises(ValueError, match="ausentes"):
        classes_de_equivalencia(base_pequena, ["idade", "cpf"])


def test_erro_quando_lista_de_qis_esta_vazia(base_pequena):
    with pytest.raises(ValueError, match="ao menos um quase-identificador"):
        classes_de_equivalencia(base_pequena, [])


def test_erro_quando_dataframe_esta_vazio():
    """Base vazia é indefinida, não trivialmente anônima.

    Sem esta guarda, k viria de um min() sobre coleção vazia e a função
    quebraria com uma exceção obscura do numpy em vez de uma mensagem útil.
    """
    df = pd.DataFrame({"idade": [], "sexo": []})

    with pytest.raises(ValueError, match="vazio"):
        classes_de_equivalencia(df, ["idade", "sexo"])


def test_dataframe_de_entrada_nao_e_modificado(base_pequena):
    """A função é pura: mede sem alterar a base recebida."""
    copia = base_pequena.copy(deep=True)

    classes_de_equivalencia(base_pequena, ["idade", "sexo"])

    pd.testing.assert_frame_equal(base_pequena, copia)
