"""Anonímetro — medida de risco de reidentificação sob a LGPD.

A superfície pública do pacote é deliberadamente pequena. O que está aqui é
contrato com quem usa a biblioteca; o que não está é detalhe interno que
podemos mudar sem quebrar ninguém.
"""

from anonimetro.equivalencia import classes_de_equivalencia
from anonimetro.k_anonimato import calcular_k_anonimato
from anonimetro.modelos import ResultadoK

__version__ = "0.1.0"

__all__ = [
    "ResultadoK",
    "calcular_k_anonimato",
    "classes_de_equivalencia",
]
