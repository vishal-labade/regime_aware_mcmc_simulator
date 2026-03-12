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


def draw_next_regime(current_regime: str, rng: np.random.Generator) -> str: 

    probs = P_BASE[REGIME_IDX[current_regime]].copy()
    next_regime = rng.choice(REGIMES, p=probs)

    return next_regime

def get_covariance_matrix(next_regime: str, config: Path) -> np.array:
    # extract portfolio stds for given regime:
    sp500_std = config['experiment_config']['regimes'][next_regime]['sp500']['std']
    _401k_std = config['experiment_config']['regimes'][next_regime]['401K']['std']
    equity_std = config['experiment_config']['regimes'][next_regime]['equity']['std']

    # Get correlations for portfolio entities:

    sp500_401k_corr = config['experiment_config']['correlations']['sp500_401K']
    sp500_equity_corr = config['experiment_config']['correlations']['sp500_equity']
    equity_401k_corr = config['experiment_config']['correlations']['401K_equity']

    std_vector = np.array([sp500_std, _401k_std, equity_std ], dtype = float)
    correlations_vector = np.array([sp500_401k_corr, sp500_equity_corr, equity_401k_corr], dtype = float)

    correlations_matrix = np.array([
        [1, correlations_vector[1], correlations_vector[0]],
        [correlations_vector[1], 1, correlations_vector[2]],
        [correlations_vector[0], correlations_vector[2], 1]  ], dtype = float)
    
    # Calculate Covariance matrix"
    covariance_matrix = np.outer(std_vector, std_vector) * correlations_matrix

    return covariance_matrix

def get_ror(next_regime: str, config: Path, rng: np.random.Generator) -> np.array:
    # Extract distribution means for portfolio for given regime:


    sp500_mean = config['experiment_config']['regimes'][str(next_regime)]['sp500']['mean']
    _401k_mean = config['experiment_config']['regimes'][next_regime]['401K']['mean']
    equity_mean = config['experiment_config']['regimes'][next_regime]['equity']['mean']

    mean_vector = np.array([sp500_mean, _401k_mean, equity_mean]  ,dtype = float)

    # Market shock and correlation adjusted rate of returns
    cov_mat = get_covariance_matrix(next_regime, config)

    simulated_returns = rng.multivariate_normal(mean_vector, cov_mat)

    return simulated_returns



def runner(p_401k, p_savings, p_stock_equity, p_ror, p_run_length, p_seed, experiment_id, log_file, config):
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
    df_columns = ['k401_contributed','savings_contributed', 'goog_initial','portfolio_contribution',
                   'k401_balance', 'savings_balance','goog_balance','portfolio_balance' ,'k401_ror', 'savings_ror', 'goog_ror']
    
    logs = json_logger(log_file, experiment_id)
    current_regime = 'normal'
    for i in range(p_run_length):

        if i == 0:
            # print(f"Run : {i}, Regime: {current_regime}")
            accumulation = {}
            jsonl_line = {}

            k401_contributed = p_401k['initial_amount']
            savings_contributed = p_savings['initial_amount']
            stock_equity_balance = p_stock_equity['initial_amount']
            k401_balance = p_401k['initial_amount']
            savings_balance = p_savings['initial_amount']
            portfolio_balance = k401_balance + stock_equity_balance + savings_balance
            portfolio_contribution = k401_contributed + savings_contributed
            savings_ror = rng.normal(p_ror['sp50'][0], p_ror['sp50'][1])
            k401_ror = rng.normal(p_ror['401K'][0], p_ror['401K'][1])
            goog_ror = rng.normal(p_ror['equity'][0], p_ror['equity'][1])\
            
            jsonl_line['year'] = 'y'+str(i)
            jsonl_line['regime'] = current_regime
            jsonl_line['k401_contributed'] = k401_contributed
            jsonl_line['k401_balance'] = k401_balance
            jsonl_line['savings_contributed'] = savings_contributed
            jsonl_line['savings_balance'] = savings_balance
            jsonl_line['stock_equity_initial_amount'] = p_stock_equity['initial_amount']
            jsonl_line['stock_equity_balance'] = stock_equity_balance
            jsonl_line['portfolio_balance'] = portfolio_balance
            jsonl_line['portfolio_contribution'] = portfolio_contribution
            jsonl_line['savings_ror'] = savings_ror
            jsonl_line['k401_ror'] = k401_ror
            jsonl_line['goog_ror'] = goog_ror

            # accumulation['y'+str(i)] = jsonl_line

            # accumulation['y'+str(i)] = [k401_contributed, savings_contributed, 
            #                         p_stock_equity['initial_amount'],portfolio_contribution,
            #                         k401_balance, savings_balance, stock_equity_balance,portfolio_balance,
            #                         k401_ror, savings_ror,  goog_ror]
            logs.log(jsonl_line, p_seed)


        else:
            accumulation = {}
            jsonl_line = {}

            next_regime = draw_next_regime(current_regime, rng)
            get_rors = get_ror(next_regime, config, rng)
            # print(f"Run : {i}, Regime: {next_regime}")
            savings_ror = get_rors[0]
            k401_ror = get_rors[1]
            goog_ror = get_rors[2]


            k401_contributed = p_401k['contribution'] + k401_contributed
            savings_contributed = p_savings['contribution']  + savings_contributed
            k401_balance = p_401k['contribution'] + k401_balance*(1 + k401_ror)
            savings_balance = p_savings['contribution'] + savings_balance*(1 + savings_ror)
            stock_equity_balance = stock_equity_balance*(1 + goog_ror)
            portfolio_balance = k401_balance + stock_equity_balance + savings_balance
            portfolio_contribution = k401_contributed + savings_contributed

            jsonl_line['year'] = 'y'+str(i)
            jsonl_line['regime'] = next_regime
            jsonl_line['k401_contributed'] = k401_contributed
            jsonl_line['k401_balance'] = k401_balance
            jsonl_line['savings_contributed'] = savings_contributed
            jsonl_line['savings_balance'] = savings_balance
            jsonl_line['stock_equity_initial_amount'] = p_stock_equity['initial_amount']
            jsonl_line['stock_equity_balance'] = stock_equity_balance
            jsonl_line['portfolio_balance'] = portfolio_balance
            jsonl_line['portfolio_contribution'] = portfolio_contribution
            jsonl_line['savings_ror'] = savings_ror
            jsonl_line['k401_ror'] = k401_ror
            jsonl_line['goog_ror'] = goog_ror
            # accumulation['y'+str(i)] = jsonl_line
            current_regime = next_regime
            # accumulation['y'+str(i)] = [k401_contributed, savings_contributed, 
            #                         p_stock_equity['initial_amount'],portfolio_contribution,
            #                         k401_balance, savings_balance, stock_equity_balance,portfolio_balance,
            #                         k401_ror, savings_ror,  goog_ror]
            logs.log(jsonl_line,p_seed)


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
        runner(k401, savings, stock_equity, rate_of_returns, v_run_length,i, experiment_id, log_file, config)




def main():
    # Parse Inputs
    run_name = "markov_simulation"
    parser = argparse.ArgumentParser(description="Markov Simulation Run")
    parser.add_argument("--experiment", help=" Experiment_id", required=True)
    args = parser.parse_args()

    # Get Paths
    paths = repo_path(__file__)
    root_path, log_path, results_path = paths.provide_paths(args.experiment)
    log_file = log_path / f"{run_name}.jsonl"

    


    config_path = root_path / "config" / f"{args.experiment}.yaml"
    # print(config_path)

    # Check config and create directories:
    if config_path.exists():
        print("Config Exists")
        paths.make_dirs()
    else:
        raise ValueError("Config Does not exist")
    
    config = extract_yaml(config_path)
    # print(config['experiment_config']['regimes'])

    # print(config['experiment_config']['monthly_expenses'])
    
    simulator(config, args.experiment, log_file)
    


if __name__ == '__main__':
    main()