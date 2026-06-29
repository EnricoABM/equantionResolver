import numpy as np
from scipy.integrate import solve_ivp
from models.base_strategy import EquationStrategy

class CorrenteMembranaStrategy(EquationStrategy):
    def solve(self, params: dict) -> dict:
        I_ionica = float(params['I_ionica'])
        Cm = float(params['Cm'])
        dVmdt = float(params['dVmdt'])
        I_m = I_ionica + Cm * dVmdt
        return {"t": [0.0], "y": {"I_m(t)": [I_m]}}

class CorrenteIonicaStrategy(EquationStrategy):
    def solve(self, params: dict) -> dict:
        I_Na = float(params['I_Na'])
        I_K = float(params['I_K'])
        I_vaz = float(params['I_vaz'])
        
        I_ionica = I_Na + I_K + I_vaz
        
        return {"t": [0.0], "y": {"I_iônica(t)": [I_ionica]}}

class CorrenteIonGenericaStrategy(EquationStrategy):
    def solve(self, params: dict) -> dict:
        G_ion = float(params['G_ion'])
        V_m = float(params['V_m'])
        E_ion = float(params['E_ion'])

        I_ion = G_ion * (V_m - E_ion)
        return {"t": [0.0], "y": {"I_ion(t)": [I_ion]}}

class PotencialMembranaStrategy(EquationStrategy):
    def solve(self, params: dict) -> dict:
        Cm = float(params['Cm'])
        G = float(params['G'])
        E_rev = float(params['E_rev'])
        I_inj = float(params['I_inj'])
        V0 = float(params['V0'])
        
        t_max = float(params.get('t_max', 50.0))
        
        t_eval = np.linspace(0, t_max, 500)
        def odes(t, y):
            V_m = y[0]
            return [(G * (V_m - E_rev) + I_inj) / Cm]
            
        sol = solve_ivp(odes, (0, t_max), [V0], t_eval=t_eval)
        return {"t": sol.t.tolist(), "y": {"V_m(t)": sol.y[0].tolist()}}

class DiferencaNulaStrategy(EquationStrategy):
    def solve(self, params: dict) -> dict:
        G = float(params['G'])
        V_m = float(params['V_m'])
        E_rev = float(params['E_rev'])
        I_inj = G * (V_m - E_rev)
        return {"t": [0.0], "y": {"I_inj(t)": [I_inj]}}

class CondutanciaEspecificaStrategy(EquationStrategy):
    def solve(self, params: dict) -> dict:
        g_K_V = float(params['g_K_V'])
        tau_V = float(params['tau_V'])
        t_max = float(params.get('t_max', 50.0))
        
        t_eval = np.linspace(0, t_max, 500)
        g_K_t = g_K_V * (1 - np.exp(-t_eval / tau_V))
        return {"t": t_eval.tolist(), "y": {"g_K(V,t)": g_K_t.tolist()}}

class ReformulacaoCondutanciaStrategy(EquationStrategy):
    def solve(self, params: dict) -> dict:
        g_bar_K = float(params['g_bar_K'])
        n_inf = float(params['n_inf'])
        tau = float(params['tau'])
        alpha = float(params['alpha'])
        t_max = float(params.get('t_max', 50.0))
        
        t_eval = np.linspace(0, t_max, 500)
        g_K_t = g_bar_K * ((n_inf * (1 - np.exp(-t_eval / tau))) ** alpha)
        return {"t": t_eval.tolist(), "y": {"g_K(V,t)": g_K_t.tolist()}}

class HodgkinHuxleyCompletoStrategy(EquationStrategy):
    def solve(self, params: dict) -> dict:
        Cm = float(params['Cm'])
        g_Na, E_Na = float(params['g_Na']), float(params['E_Na'])
        g_K, E_K = float(params['g_K']), float(params['E_K'])
        g_V, E_V = float(params['g_V']), float(params['E_V'])
        I_inj = float(params['I_inj'])
        t_max = float(params.get('t_max', 50.0))
        
        y0 = [float(params['V0']), float(params['m0']), float(params['h0']), float(params['n0'])]
        t_eval = np.linspace(0, t_max, 500)
        
        def hh_system(t, y):
            V, m, h, n = y
            alpha_n = 0.01 * (V + 55) / (1 - np.exp(-(V + 55) / 10)) if V != -55 else 0.1
            beta_n = 0.125 * np.exp(-(V + 65) / 80)
            alpha_m = 0.1 * (V + 40) / (1 - np.exp(-(V + 40) / 10)) if V != -40 else 1.0
            beta_m = 4.0 * np.exp(-(V + 65) / 18)
            alpha_h = 0.07 * np.exp(-(V + 65) / 20)
            beta_h = 1.0 / (1 + np.exp(-(V + 35) / 10))
            
            n_inf, tau_n = alpha_n / (alpha_n + beta_n), 1.0 / (alpha_n + beta_n)
            m_inf, tau_m = alpha_m / (alpha_m + beta_m), 1.0 / (alpha_m + beta_m)
            h_inf, tau_h = alpha_h / (alpha_h + beta_h), 1.0 / (alpha_h + beta_h)
            
            dVdt = (I_inj - (g_Na * (m**3) * h * (V - E_Na) + g_K * (n**4) * (V - E_K) + g_V * (V - E_V))) / Cm
            dmdt = (m_inf - m) / tau_m
            dhdt = (h_inf - h) / tau_h
            dndt = (n_inf - n) / tau_n
            return [dVdt, dmdt, dhdt, dndt]
            
        sol = solve_ivp(hh_system, (0, t_max), y0, t_eval=t_eval, method='Radau')
        return {
            "t": sol.t.tolist(),
            "y": {
                "V_m (mV)": sol.y[0].tolist(),
                "m (Ativação Na)": sol.y[1].tolist(),
                "h (Inativação Na)": sol.y[2].tolist(),
                "n (Ativação K)": sol.y[3].tolist()
            }
        }