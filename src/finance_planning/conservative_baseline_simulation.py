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
            print(f"Run : {i}, Regime: {current_regime}")
            accumulation = {}
            jsonl_line = {}

            k401_contributed = p_401k['initial_amount']
            savings_contributed = p_savings['initial_amount']
            stock_equity_balance = p_stock_equity['initial_amount']
            k401_balance = p_401k['initial_amount']
            savings_balance = p_savings['initial_amount']
            portfolio_balance = k401_balance + stock_equity_balance + savings_balance
            portfolio_contribution = k401_contributed + savings_contributed
            savings_ror = p_ror['sp500']
            k401_ror = p_ror['401K']
            goog_ror = p_ror['equity']
            
            jsonl_line['year'] = 'y'+str(i)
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

          
            savings_ror = p_ror['sp500']
            k401_ror = p_ror['401K']
            goog_ror = p_ror['equity']


            k401_contributed = p_401k['contribution'] + k401_contributed
            savings_contributed = p_savings['contribution']  + savings_contributed
            k401_balance = p_401k['contribution'] + k401_balance*(1 + k401_ror)
            savings_balance = p_savings['contribution'] + savings_balance*(1 + savings_ror)
            stock_equity_balance = stock_equity_balance*(1 + goog_ror)
            portfolio_balance = k401_balance + stock_equity_balance + savings_balance
            portfolio_contribution = k401_contributed + savings_contributed

            jsonl_line['year'] = 'y'+str(i)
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
    rate_of_returns['sp500'] =  config['experiment_config']['baseline_ror']['conservative']['sp500']
    rate_of_returns['401K'] =  config['experiment_config']['baseline_ror']['conservative']['401K']
    rate_of_returns['equity'] =  config['experiment_config']['baseline_ror']['conservative']['equity']

    v_run_length = config['years_n']
    num_sims = config['simulations_n']

    num_sims = 1
    # return_df = pd.DataFrame()

    for i in range(num_sims):
        runner(k401, savings, stock_equity, rate_of_returns, v_run_length,i, experiment_id, log_file, config)



def main():
    # Parse Inputs
    run_name = "conservative_baseline_simulation"
    parser = argparse.ArgumentParser(description="Markov Simulation Run")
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

    # print(config['experiment_config']['monthly_expenses'])
    
    simulator(config, args.experiment, log_file)
    


if __name__ == '__main__':
    main()