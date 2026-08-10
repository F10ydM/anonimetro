"""Estruturas de resultado do Anonímetro.

Decisão de arquitetura: os resultados são dataclasses CONGELADAS (frozen), não
dicionários. Três consequências práticas:

1. Um erro de digitação vira erro do editor, não KeyError em tempo de execução.
2. O gerador de parecer recebe o resultado e não consegue corrompê-lo.
3. Só guardamos o que é MEDIDO. Tudo que é derivado (risco máximo, percentuais,
   veredito sobre o limiar) vira `property` — não há como o objeto ficar
   internamente inconsistente, porque não há redundância para desalinhar.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ResultadoK:
    """Resultado da análise de k-anonimato sobre um conjunto de quase-identificadores.

    Atributos medidos (todos contados a partir das classes de equivalência):

    total_registros
        Número de registros analisados.
    quase_identificadores
        Os QIs usados, como tupla — imutável, para casar com o frozen.
    total_classes
        Quantas classes de equivalência a combinação de QIs produziu.
    k_minimo
        O k propriamente dito: o tamanho da MENOR classe de equivalência.
    registros_unicos
        Registros que estão sozinhos em sua classe (classe de tamanho 1).
        Numericamente igual ao número de classes unitárias — uma classe de
        tamanho 1 contém exatamente 1 registro. São conceitos distintos que
        coincidem, por isso guardamos apenas um.
    k_alvo
        O limiar de conformidade adotado pelo analista. NÃO é uma constante da
        literatura: é uma escolha de política, e precisa ser declarada como tal
        no parecer.
    registros_abaixo_do_alvo
        Quantos registros estão em classes menores que `k_alvo`.
    risco_medio
        Risco médio de reidentificação no modelo *prosecutor*: a média, sobre
        todos os registros, de 1/|classe do registro|.
    """

    total_registros: int
    quase_identificadores: tuple[str, ...]
    total_classes: int
    k_minimo: int
    registros_unicos: int
    k_alvo: int
    registros_abaixo_do_alvo: int
    risco_medio: float

    # ------------------------------------------------------------------ #
    # Derivados. Nada aqui é armazenado — é tudo calculado sob demanda.
    # ------------------------------------------------------------------ #

    @property
    def risco_maximo(self) -> float:
        """Risco do registro mais exposto da base, no modelo *prosecutor*: 1/k.

        Com k=1 o risco máximo é 1,0 — há alguém identificável com certeza.
        """
        return 1.0 / self.k_minimo

    @property
    def percentual_unicos(self) -> float:
        """Fração da base, em %, composta por indivíduos unicamente identificáveis."""
        return 100.0 * self.registros_unicos / self.total_registros

    @property
    def percentual_abaixo_do_alvo(self) -> float:
        """Fração da base, em %, que não atinge o limiar `k_alvo`."""
        return 100.0 * self.registros_abaixo_do_alvo / self.total_registros

    @property
    def atende_ao_alvo(self) -> bool:
        """True se TODA classe de equivalência tem ao menos `k_alvo` registros."""
        return self.k_minimo >= self.k_alvo
