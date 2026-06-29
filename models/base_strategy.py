from abc import ABC, abstractmethod

class EquationStrategy(ABC):
    @abstractmethod
    def solve(self, params: dict) -> dict:
        """
        Executa a resolução matemática da equação.
        Deve retornar um dicionário no formato: {"t": [...], "y": {"NomeVariavel": [...]}}
        """
        pass