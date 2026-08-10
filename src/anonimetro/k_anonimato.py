"""Cálculo de k-anonimato e do risco de reidentificação no modelo *prosecutor*.

Referência: SWEENEY, L. "k-anonymity: a model for protecting privacy".
International Journal of Uncertainty, Fuzziness and Knowledge-Based Systems,
v. 10, n. 5, p. 557-570, 2002.

Uma base satisfaz k-anonimato quando toda classe de equivalência tem ao menos
k registros — ou seja, nenhum indivíduo pode ser isolado a menos de um grupo de
k pessoas indistinguíveis entre si.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
import pandas as pd

from anonimetro.equivalencia import classes_de_equivalencia
from anonimetro.modelos import ResultadoK


def calcular_k_anonimato(
    df: pd.DataFrame,
    quase_identificadores: Sequence[str],
    k_alvo: int = 5,
) -> ResultadoK:
    """Mede o k-anonimato de `df` sobre `quase_identificadores`.

    Parâmetros
    ----------
    df
        Base a analisar. Não é modificada.
    quase_identificadores
        Colunas cuja combinação pode isolar um indivíduo.
    k_alvo
        Limiar de conformidade. O default 5 é uma convenção difundida em saúde
        e estatística oficial, NÃO uma exigência da LGPD — a lei não fixa
        número. O valor é escolha do analista e deve ser declarado no parecer.

    Retorna
    -------
    ResultadoK

    Levanta
    -------
    ValueError
        Se `k_alvo` for menor que 1, ou pelos motivos de
        `classes_de_equivalencia` (QIs vazios/ausentes, DataFrame vazio).
    """
    if k_alvo < 1:
        raise ValueError(f"k_alvo deve ser >= 1; recebido {k_alvo}.")

    classes = classes_de_equivalencia(df, quase_identificadores)
    tamanhos = classes.to_numpy()

    total_registros = int(tamanhos.sum())

    # Risco *prosecutor* de um registro = 1 / (tamanho da sua classe).
    # O risco médio é a média disso sobre TODOS os registros, e não sobre as
    # classes — uma classe de 5.000 pessoas não pode pesar o mesmo que uma de 2.
    # Daí o peso `tamanhos` no np.average.
    risco_medio = float(np.average(1.0 / tamanhos, weights=tamanhos))

    return ResultadoK(
        total_registros=total_registros,
        quase_identificadores=tuple(quase_identificadores),
        total_classes=int(tamanhos.size),
        k_minimo=int(tamanhos.min()),
        registros_unicos=int((tamanhos == 1).sum()),
        k_alvo=k_alvo,
        registros_abaixo_do_alvo=int(tamanhos[tamanhos < k_alvo].sum()),
        risco_medio=risco_medio,
    )
