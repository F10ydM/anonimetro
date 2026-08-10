"""Classes de equivalência — a operação de base de todo o Anonímetro.

Uma *classe de equivalência* é o conjunto de registros que compartilham
exatamente os mesmos valores de quase-identificadores. Dentro de uma classe, os
registros são indistinguíveis entre si para quem só dispõe dos QIs.

Este módulo existe separado porque k-anonimato, l-diversidade e t-closeness
partem todos do mesmo agrupamento. Calcular uma vez e passar adiante é mais
barato e mais testável do que guardar estado em uma classe.
"""

from __future__ import annotations

from collections.abc import Sequence

import pandas as pd


def classes_de_equivalencia(
    df: pd.DataFrame,
    quase_identificadores: Sequence[str],
) -> pd.Series:
    """Agrupa `df` pelos quase-identificadores e devolve o TAMANHO de cada classe.

    Parâmetros
    ----------
    df
        Base a analisar. Não é modificada.
    quase_identificadores
        Colunas cuja combinação pode isolar um indivíduo. Sozinhas não
        identificam ninguém; combinadas, frequentemente sim.

    Retorna
    -------
    pd.Series
        Índice = combinação de valores dos QIs; valor = número de registros
        naquela combinação. A soma da Series é igual a `len(df)`.

    Levanta
    -------
    ValueError
        Se a lista de QIs estiver vazia, se algum QI não existir no DataFrame,
        ou se o DataFrame estiver vazio.

    Notas
    -----
    `dropna=False` preserva NaN como um valor de agrupamento legítimo. Isso é
    deliberado: descartar registros com QI ausente subestimaria o risco, porque
    os registros sumiriam da conta em vez de aparecerem como o que são.

    ATENÇÃO — isto trata apenas NaN de verdade. Sentinelas textuais como "?",
    "N/A" ou "" continuam sendo tratados como categorias comuns e formam suas
    próprias classes de equivalência. O dataset Adult/UCI usa exatamente "?", o
    que significa que ele PRECISA ser normalizado antes de chegar aqui.

    `observed=True` importa quando algum QI é `Categorical`: sem ele, o pandas
    gera o produto cartesiano completo das categorias declaradas, inclusive as
    combinações que não ocorrem na base. Isso criaria classes de tamanho zero e
    jogaria o k para 0 — um bug silencioso que só aparece com dados categóricos.
    """
    if not quase_identificadores:
        raise ValueError(
            "É preciso informar ao menos um quase-identificador. "
            "Sem QIs não existe classe de equivalência, e a pergunta sobre "
            "k-anonimato não faz sentido."
        )

    ausentes = [c for c in quase_identificadores if c not in df.columns]
    if ausentes:
        raise ValueError(
            f"Quase-identificadores ausentes no DataFrame: {ausentes}. "
            f"Colunas disponíveis: {list(df.columns)}"
        )

    if df.empty:
        raise ValueError(
            "O DataFrame está vazio. Uma base sem registros não é anônima nem "
            "identificada — a pergunta é indefinida, não trivialmente segura."
        )

    return df.groupby(
        list(quase_identificadores),
        dropna=False,
        observed=True,
        sort=False,
    ).size()
