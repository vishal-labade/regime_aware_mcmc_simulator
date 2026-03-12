

import numpy as np
import pandas as pd
from typing import Any, Dict, List
from pathlib import Path

from finance_planning.repo_root import repo_path
from finance_planning.utilities import extract_yaml


naive_run = "naive_simulation"
baseline_run = "baseline_simulation"
conservative_run = "conservative_baseline_simulation"
markov_run = "markov_simulation"
semimarkov_run = "semimarkov_simulation"

def get_paths(experiment_id: str):
    paths = repo_path(__file__)
    root_path, log_path, results_path = paths.provide_paths(experiment_id)
    return root_path, log_path, results_path
    


def sim_summary(experiment_id: str, run_mode: str):
    root_path, log_path, results_path = get_paths(experiment_id)
    file_path = log_path / f"{run_mode}.jsonl"
    results_csv_path = results_path / f"{run_mode}.csv"
    md_path = results_path / f"summary.md"

    config_path = root_path / "config" / f"{experiment_id}.yaml"
    print(config_path)

    # Check config and create directories:
    if config_path.exists():
        print("Config Exists")
        config = extract_yaml(config_path)
    else:
        raise ValueError("Config Does not exist")
    
    

    year = f"y{(config['years_n']-1)}"

    df = pd.read_json(file_path, lines=True)
    print((year))
    df = df[df["year"]=='y19']
    df_gb = df.groupby('experiment_id').agg(
        # Using Max 
        k401_contributed = ('k401_contributed', 'max'),
        savings_contributed = ('savings_contributed', 'max'),
        equity_initial_amount = ('stock_equity_initial_amount', 'max'),
        portfolio_contribution = ('portfolio_contribution', 'max'),

        k401_bal_median = ('k401_balance', 'median'),
        savings_bal_median = ('savings_balance', 'median'),
        equity_bal_median = ('stock_equity_balance', 'median'),
        portfolio_bal_median = ('portfolio_balance', 'median'),

        k401_bal_mean = ('k401_balance', 'mean'),
        savings_bal_mean = ('savings_balance', 'mean'),
        equity_bal_mean = ('stock_equity_balance', 'mean'),
        portfolio_bal_mean = ('portfolio_balance', 'mean'),

        k401_bal_sem = ('k401_balance', 'sem'),
        savings_bal_sem = ('savings_balance', 'sem'),
        equity_bal_sem = ('stock_equity_balance', 'sem'),
        portfolio_bal_sem = ('portfolio_balance', 'sem')
    )
    df_gb.reset_index(inplace=True)

    print(df_gb.head(2))

    df_gb[ 'k401_contributed'] =df_gb[ 'k401_contributed'].astype(float)
    df_gb[ 'savings_contributed'] =df_gb[ 'savings_contributed'].astype(float)
    df_gb[ 'equity_initial_amount'] =df_gb[ 'equity_initial_amount'].astype(float)
    df_gb[ 'portfolio_contribution'] =df_gb[ 'portfolio_contribution'].astype(float)

    df_gb['k401_bal_CI_low'] =  np.round(df_gb['k401_bal_mean'] - 1.96* df_gb['k401_bal_sem'], 0)
    df_gb['k401_bal_CI_hi'] = np.round(df_gb['k401_bal_mean'] + 1.96* df_gb['k401_bal_sem'], 0)


    df_gb['savings_bal_CI_low'] =  np.round(df_gb['savings_bal_mean'] - 1.96* df_gb['savings_bal_sem'], 0)
    df_gb['savings_bal_CI_hi'] = np.round(df_gb['savings_bal_mean'] + 1.96* df_gb['savings_bal_sem'], 0)



    df_gb['equity_bal_CI_low'] =  np.round(df_gb['equity_bal_mean'] - 1.96* df_gb['equity_bal_sem'], 0)
    df_gb['equity_bal_CI_hi'] = np.round(df_gb['equity_bal_mean'] + 1.96* df_gb['equity_bal_sem'], 0)
    

    df_gb['portfolio_bal_CI_low'] =  np.round(df_gb['portfolio_bal_mean'] - 1.96* df_gb['portfolio_bal_sem'], 0)
    df_gb['portfolio_bal_CI_hi'] = np.round(df_gb['portfolio_bal_mean'] + 1.96* df_gb['portfolio_bal_sem'], 0)
     
    
    column_list = ['experiment_id','k401_contributed', 'k401_bal_mean', 'k401_bal_median', 'k401_bal_CI_low', 'k401_bal_CI_hi',
                   'savings_contributed','savings_bal_mean',  'savings_bal_median', 'savings_bal_CI_low' , 'savings_bal_CI_hi', 
                   'equity_initial_amount', 'equity_bal_mean', 'equity_bal_median', 'equity_bal_CI_low', 'equity_bal_CI_hi', 
                   'portfolio_contribution', 'portfolio_bal_mean', 'portfolio_bal_median', 'portfolio_bal_CI_low', 'portfolio_bal_CI_hi']
    
    df_dump = df_gb[column_list]
    df_dump = df_dump.round(decimals=0)
    df_dump.to_csv(results_csv_path, float_format='%.0f')

    markdown_table = df_dump.to_markdown(index=False,  floatfmt=",.0f")
    print("--- Markdown Table Output ---")
    print(markdown_table)
    print("-----------------------------")

    lines = []
    lines.append(f"## {run_mode} — {experiment_id}")
    lines.append("")
    lines.append(f"> Generated at: ")
    lines.append("")
    lines.append(markdown_table)

    if md_path.exists():
        old_text = md_path.read_text() + "\n"
        final_text = old_text + "\n".join(lines) + "\n"
    else:
        final_text =  "\n".join(lines) + "\n"


    # Combine old and new texts and write them back
    md_path.write_text( final_text, encoding="utf-8")

    # md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

   
    # try:
    #     with open(md_path, 'w', encoding='utf-8') as f:
    #         f.write("# Markov Summary")
    #         f.write(" ")
    #         f.write(markdown_table)
    #     print(f"Successfully saved DataFrame to {md_path}")
    # except IOError as e:
    #     print(f"Error writing to file {md_path}: {e}")



 






    

