

import argparse
from pathlib import Path
import yaml
from typing import Any, Dict, List
import pandas as pd
import numpy as np



from finance_planning.repo_root import repo_path
from finance_planning.logging_jsonl import json_logger
from finance_planning.contributions import get_yearly_contributions
from finance_planning.utilities import extract_yaml

REGIMES = ["bull", "normal", "stagnation", "crisis"]
REGIME_IDX = {r: i for i, r in enumerate(REGIMES)}

# Base transition matrix (time-homogeneous baseline)
P_BASE = np.array([
    [0.70, 0.25, 0.04, 0.01],  # bull ->
    [0.15, 0.70, 0.12, 0.03],  # normal ->
    [0.08, 0.22, 0.60, 0.10],  # stagnation ->
    [0.10, 0.55, 0.25, 0.10],  # crisis ->
], dtype=float)

def _normalize(p: np.ndarray) -> np.ndarray:
    """
    Clips the probability array to avoid negatives.
    Returned probabilities are normalized by taking ratio of prob/sum(probs)
    
    :param p: Description
    :type p: np.ndarray
    :return: Description
    :rtype: ndarray[_AnyShape, dtype[Any]]
    """
    p = np.clip(p, 0.0, None)
    s = p.sum()
    return p / s if s > 0 else np.ones_like(p) / len(p)

def adjusted_transition_probs(current_regime: str, run_len: int) -> np.ndarray:
    """
    Semi-Markov-ish tweak:
      - If 'bull' persists for many years, gradually increase odds of leaving bull,
        especially into stagnation/crisis.
      - If 'crisis' persists, slightly increase odds of exiting to normal.
    This is intentionally simple (transparent + stable).
    Parameters to be optimized for later iterations:
        Run length for Bull Markets: 4 Years seems to be too long.
        Run length for Crisis Markets: 2 years seems to be OK. If it more than 2 years need to more actively move to NORMAL.

    """
    base = P_BASE[REGIME_IDX[current_regime]].copy()

    if current_regime == "bull" and run_len >= 4:
        # Shift some probability mass away from staying in bull as run gets long
        extra = min(0.02 * (run_len - 3), 0.10)  # cap the effect
        # take from "stay bull"
        base[REGIME_IDX["bull"]] -= extra
        # allocate more to stagnation + crisis (mostly stagnation)
        base[REGIME_IDX["stagnation"]] += 0.70 * extra
        base[REGIME_IDX["crisis"]] += 0.30 * extra

    if current_regime == "crisis" and run_len >= 2:
        # Crises rarely persist forever; nudge toward normal as duration increases
        extra = min(0.05 * (run_len - 1), 0.15)
        base[REGIME_IDX["crisis"]] -= extra
        base[REGIME_IDX["normal"]] += extra

    return _normalize(base)

def draw_next_regime(rng: np.random.Generator, current_regime: str, run_len: int) -> str:
    """
    Use semi-Markovish method to determine the next regime.
    Uses adjusted_transition_probs function to adjust the probabilities further based on current regime run.
        adjusted_transition_probs: Internally normalizes the probabilities.
    Finally uses np choice to select appropriate regime.
    
    :param rng: Description
    :type rng: np.random.Generator
    :param current_regime: Description
    :type current_regime: str
    :param run_len: Description
    :type run_len: int
    :return: Description
    :rtype: str
    """
    probs = adjusted_transition_probs(current_regime, run_len)
    return rng.choice(REGIMES, p=probs)

# ----------------------------
# Parameters (nominal, annual)
# These are *arithmetic mean* + *log-vol proxy* inputs.
# We'll convert mean to a log-return drift per regime.
# ----------------------------
# Equity proxy (VOO-like)
VOO_ARITH_PARAMS = {
    "bull":       (0.12, 0.16),
    "normal":     (0.08, 0.18),
    "stagnation": (0.04, 0.15),
    "crisis":     (-0.20, 0.30),
}

# Bond sleeve proxy (simple stylized behavior)
BOND_ARITH_PARAMS = {
    "bull":       (0.03, 0.06),
    "normal":     (0.03, 0.05),
    "stagnation": (0.04, 0.05),
    "crisis":     (0.06, 0.08),
}

# Regime-specific correlation / "market factor weight"
RHO_BY_REGIME = {
    "bull": 0.75,
    "normal": 0.80,
    "stagnation": 0.85,
    "crisis": 0.95,
}

# Asset-specific exposure to the market factor (beta-like)
# (Bonds: low beta; can even be slightly negative in crisis)
BETA_ASSET = {
    "VOO":   {"bull": 1.00, "normal": 1.00, "stagnation": 1.00, "crisis": 1.00},
    "GOOG":  {"bull": 1.10, "normal": 1.10, "stagnation": 1.05, "crisis": 1.05},
    "BOND":  {"bull": 0.20, "normal": 0.15, "stagnation": 0.10, "crisis": -0.05},
}


def arith_to_log_mu(mu_arith: float, sigma: float) -> float:
    """
    Convert an assumed arithmetic mean return 'mu_arith' and log-vol proxy 'sigma'
    into a log-return drift mu_log such that:
      E[R] ≈ mu_arith  when  R = exp(mu_log + sigma*Z) - 1.
    """
    # Guard: arithmetic mean cannot be <= -1 for log conversion
    mu_arith = max(mu_arith, -0.95)
    return np.log1p(mu_arith) - 0.5 * (sigma ** 2)

def log_return(mu_arith: float, sigma: float, shock: float) -> float:
    """
    Produce arithmetic return from lognormal model:
      r = exp(mu_log + sigma * shock) - 1
    """
    mu_log = arith_to_log_mu(mu_arith, sigma)
    return float(np.exp(mu_log + sigma * shock) - 1.0)

def correlated_shock(z_m: float, z_i: float, rho: float, beta: float) -> float:
    """
    One-factor structure:
      base = rho*z_m + sqrt(1-rho^2)*z_i
      shock = beta * base
    """
    base = rho * z_m + np.sqrt(max(0.0, 1.0 - rho**2)) * z_i
    return beta * base

# ----------------------------
def runner(p_401k, p_savings, p_equity, p_seed, experiment_id, log_file, config, num_years):

    """
    Regime-switching, lognormal returns, regime-varying correlation,
    semi-Markov-ish transitions, and wealth compounding.

    Returns a DataFrame with year-by-year wealth and (optionally) asset returns.
    """
    stock_equity_balance = 0
    savings_contributed = 0
    k401_contributed = 0
    savings_balance = 0
    k401_balance = 0
    initial_contribution_balance = 0
    accumulation = {}
    jsonl_line = {}
    accumulation_df = pd.DataFrame()
    seed = p_seed
    rng = np.random.default_rng(seed=seed)
    random_ror = 0
    regime_json = ''
    df_columns = ['k401_contributed','savings_contributed', 'goog_initial', 'portfolio_contribution',
                   'k401_balance','savings_balance', 'goog_balance',  'portfolio_balance',
                   'k401_ror', 'savings_ror', 'goog_ror','peak','max_dd']
    
    start_regime = "normal"
    track_assets = True
    years = num_years
    vfifx_equity_wt = 0.90
    track_assets = True

    rng = np.random.default_rng(seed)

    regime = start_regime
    run_len = 1

    # wealth = initial_wealth
    peak = 0
    max_dd = 0.0

    rows = []
    logs = json_logger(log_file, experiment_id)
    for t in range(1, years + 1):
        if t == 1:
            k401_contributed = p_401k['initial_amount']
            savings_contributed = p_savings['initial_amount']
            stock_equity_balance = p_equity['initial_amount']
            k401_balance = p_401k['initial_amount']
            savings_balance = p_savings['initial_amount']
            savings_ror = 0
            k401_ror = 0
            goog_ror = 0
            portfolio_balance = k401_balance + stock_equity_balance + savings_balance
            portfolio_contribution = k401_contributed + savings_contributed
            regime_json = start_regime


        if t > 1:
            next_regime = draw_next_regime(rng, regime, run_len)
            if next_regime == regime:
                run_len += 1
            else:
                regime = next_regime
                run_len = 1

            rho = RHO_BY_REGIME[regime]
            regime_json = regime

            # Shared market shock + idiosyncratic shocks
            z_m = rng.normal()
            z_voo = rng.normal()
            z_goog = rng.normal()
            z_eq = rng.normal()     # VFIFX equity sleeve idio
            z_bond = rng.normal()   # bond sleeve idio

            # --- VOO (equity proxy)
            mu_voo, sig_voo = VOO_ARITH_PARAMS[regime]
            shock_voo = correlated_shock(z_m, z_voo, rho=rho, beta=BETA_ASSET["VOO"][regime])
            r_voo = log_return(mu_voo, sig_voo, shock_voo)

            # --- GOOG (more vol + slightly higher mean in bull/normal)
            mu_bump = 0.02 if regime in ("bull", "normal") else 0.00
            mu_goog = mu_voo + mu_bump
            sig_goog = 1.25 * sig_voo
            shock_goog = correlated_shock(z_m, z_goog, rho=rho, beta=BETA_ASSET["GOOG"][regime])
            r_goog = log_return(mu_goog, sig_goog, shock_goog)

            # --- VFIFX (stylized: equity sleeve + bond sleeve)
            # equity sleeve: smoother than VOO
            mu_eq = 0.95 * mu_voo
            sig_eq = 0.80 * sig_voo
            shock_eq = correlated_shock(z_m, z_eq, rho=rho, beta=0.9 * BETA_ASSET["VOO"][regime])
            r_eq = log_return(mu_eq, sig_eq, shock_eq)

            # bond sleeve: different regime behavior + low/negative beta in crisis
            mu_b, sig_b = BOND_ARITH_PARAMS[regime]
            shock_b = correlated_shock(z_m, z_bond, rho=rho, beta=BETA_ASSET["BOND"][regime])
            r_bond = log_return(mu_b, sig_b, shock_b)

            r_vfifx = vfifx_equity_wt * r_eq + (1.0 - vfifx_equity_wt) * r_bond

            # Portfolio return and wealth update
            # r_port = w_voo * r_voo + w_vfifx * r_vfifx + w_goog * r_goog
            # Update Portfolio Values:
            k401_contributed = p_401k['contribution'] + k401_contributed
            savings_contributed = p_savings['contribution']  + savings_contributed
            k401_balance = p_401k['contribution'] + k401_balance*(1 + r_vfifx)
            savings_balance = p_savings['contribution'] + savings_balance*(1 + r_voo)
            stock_equity_balance = stock_equity_balance*(1 + r_goog)
            portfolio_balance = k401_balance + stock_equity_balance + savings_balance
            portfolio_contribution = k401_contributed + savings_contributed
            # wealth *= (1.0 + r_port)

            # Drawdown tracking
            peak = max(peak, portfolio_balance)
            dd = 1.0 - portfolio_balance / peak
            max_dd = max(max_dd, dd)
            savings_ror = r_voo
            k401_ror = r_vfifx
            goog_ror = r_goog
            
        # accumulation['y'+str(t)] = [k401_contributed, savings_contributed, 
        #                             p_equity['initial_amount'], portfolio_contribution,
        #                             k401_balance, savings_balance, stock_equity_balance, portfolio_balance,
        #                             k401_ror, savings_ror,  goog_ror, peak, max_dd]
        jsonl_line['year'] = 'y'+str(t-1)
        jsonl_line['regime'] = regime_json
        jsonl_line['k401_contributed'] = k401_contributed
        jsonl_line['k401_balance'] = k401_balance
        jsonl_line['savings_contributed'] = savings_contributed
        jsonl_line['savings_balance'] = savings_balance
        jsonl_line['stock_equity_initial_amount'] = p_equity['initial_amount']
        jsonl_line['stock_equity_balance'] = stock_equity_balance
        jsonl_line['portfolio_balance'] = portfolio_balance
        jsonl_line['portfolio_contribution'] = portfolio_contribution
        jsonl_line['savings_ror'] = savings_ror
        jsonl_line['k401_ror'] = k401_ror
        jsonl_line['goog_ror'] = goog_ror
        jsonl_line['peak'] = peak
        jsonl_line['max_dd'] = max_dd
        logs.log(jsonl_line, p_seed)

    # accumulation_df = pd.DataFrame.from_dict(accumulation, orient='index', columns=df_columns)
    # accumulation_df['sim_run'] = f"SIM_"+str(p_seed)
    # accumulation_df['seed_value'] = str(p_seed)
    # return accumulation_df



def simulator(config: Dict, experiment_id, log_file):
    yearly_contribution, initial_contribution = get_yearly_contributions(config)
    # print(yearly_contribution)

    # print("======================================================")

    # print(initial_contribution)

    v_401k = yearly_contribution['401K']
    v_savings = yearly_contribution['yearly_savings']
    k401 = {}
    savings = {}
    stock_equity = {}

    k401['initial_amount'] = initial_contribution['self_401K'] + initial_contribution['spouse_401K']
    k401['contribution'] = yearly_contribution['401K']
    savings['initial_amount'] = initial_contribution['index_fund']
    savings['contribution'] = yearly_contribution['yearly_savings']
    stock_equity['initial_amount'] = initial_contribution['stocks']

    rate_of_returns = {}
    rate_of_returns['sp50'] = (config['experiment_config']['portfolio_variance']['sp500']['mean'], config['experiment_config']['portfolio_variance']['sp500']['std'])
    rate_of_returns['401K'] = (config['experiment_config']['portfolio_variance']['401K']['mean'], config['experiment_config']['portfolio_variance']['401K']['std'])
    rate_of_returns['equity'] = (config['experiment_config']['portfolio_variance']['equity']['mean'], config['experiment_config']['portfolio_variance']['equity']['std'])

    v_run_length = config['years_n']
    num_sims = config['simulations_n']

    # num_sims = 2
    # return_df = pd.DataFrame()

    for i in range(num_sims):
                #  p_401k, p_savings, p_equity, p_seed, experiment_id, log_file, config)
        runner(k401, savings, stock_equity,i, experiment_id, log_file, config, v_run_length)




def main():
    # Parse Inputs
    run_name = "semimarkov_simulation"
    parser = argparse.ArgumentParser(description="Semi-Markov Simulation Run")
    parser.add_argument("--experiment", help=" Experiment_id", required=True)
    args = parser.parse_args()

    # Get Paths
    paths = repo_path(__file__)
    root_path, log_path, results_path = paths.provide_paths(args.experiment)
    log_file = log_path / f"{run_name}.jsonl"

    


    config_path = root_path / "config" / f"{args.experiment}.yaml"
    print(config_path)

    # Check config and create directories:
    if config_path.exists():
        print("Config Exists")
        paths.make_dirs()
    else:
        raise ValueError("Config Does not exist")
    
    config = extract_yaml(config_path)
    print(config['experiment_config']['regimes'])

    # print(config['experiment_config']['monthly_expenses'])
    
    simulator(config, args.experiment, log_file)
    


if __name__ == '__main__':
    main()