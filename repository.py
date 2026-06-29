import json
import os
from abc import ABC, abstractmethod

class FormulaRepository(ABC):
    @abstractmethod
    def get_all(self) -> dict:
        pass
    
    @abstractmethod
    def get_by_id(self, formula_id: str) -> dict:
        pass
    
    @abstractmethod
    def update_name(self, formula_id: str, new_name: str) -> bool:
        pass

class JSONFormulaRepository(FormulaRepository):
    def __init__(self, filepath="formulas.json"):
        self.filepath = filepath
        if not os.path.exists(self.filepath):
            self._create_default_data()

    def _load_data(self) -> dict:
        with open(self.filepath, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _save_data(self, data: dict):
        with open(self.filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    def get_all(self) -> dict:
        return self._load_data()

    def get_by_id(self, formula_id: str) -> dict:
        return self._load_data().get(formula_id)

    def update_name(self, formula_id: str, new_name: str) -> bool:
        data = self._load_data()
        if formula_id in data:
            data[formula_id]["nome"] = new_name
            self._save_data(data)
            return True
        return False

    def _create_default_data(self):
        # Popula o JSON inicialmente com os dados científicos passados
        default_data = {
            "potencial_membrana": {
                "nome": "Potencial da Membrana (Simplificado)",
                "latex": r"C_m \frac{\mathrm{d}V_m(t)}{\mathrm{d}t} = G(V,t)(V_m - E_{\text{rev}}) + I_{\text{inj}}(t)",
                "parametros": ["Cm", "G", "E_rev", "I_inj", "V0", "t_max"]
            },
            "condutancia_k": {
                "nome": "Condutância Específica de Potássio",
                "latex": r"g_K(V,t) = g_K(V) \left( 1 - \mathrm{e}^{-t/\tau(V)} \right)",
                "parametros": ["g_K_V", "tau_V", "t_max"]
            },
            "hodgkin_huxley_completo": {
                "nome": "Modelo Completo Hodgkin-Huxley (4 ODEs)",
                "latex": r"C_m \frac{\mathrm{d}V_m}{\mathrm{dt}} = \bar{g}_{Na} m^3 h (V_m - E_{Na}) + \bar{g}_K n^4 (V_m - E_K) + \bar{g}_L (V_m - E_L) + I_{inj}",
                "parametros": ["Cm", "g_Na", "E_Na", "g_K", "E_K", "g_L", "E_L", "I_inj", "V0", "m0", "h0", "n0", "t_max"]
            }
        }
        self._save_data(default_data)