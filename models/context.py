from typing import Dict
from models.base_strategy import EquationStrategy
from models.strategies import (
    CorrenteMembranaStrategy, CorrenteIonicaStrategy, CorrenteIonGenericaStrategy,
    PotencialMembranaStrategy, DiferencaNulaStrategy, CondutanciaEspecificaStrategy,
    ReformulacaoCondutanciaStrategy, HodgkinHuxleyCompletoStrategy
)

class SolverContext:
    def __init__(self):
        # Mapeamento estrito entre o ID do JSON e a classe de resolução (Strategy)
        self._strategies: Dict[str, EquationStrategy] = {
            "corrente_membrana": CorrenteMembranaStrategy(),
            "corrente_ionica": CorrenteIonicaStrategy(),
            "corrente_ion_generica": CorrenteIonGenericaStrategy(),
            "potencial_membrana_geral": PotencialMembranaStrategy(),
            "reformulacao_diferenca_nula": DiferencaNulaStrategy(),
            "condutancia_especifica": CondutanciaEspecificaStrategy(),
            "reformulacao_condutancia": ReformulacaoCondutanciaStrategy(),
            "hodgkin_huxley_completo": HodgkinHuxleyCompletoStrategy()
        }

    def execute(self, formula_id: str, params: dict) -> dict:
        strategy = self._strategies.get(formula_id)
        if not strategy:
            raise ValueError(f"Estratégia matemática para '{formula_id}' não foi implementada.")
        return strategy.solve(params)