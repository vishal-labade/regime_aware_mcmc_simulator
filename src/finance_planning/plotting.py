
import numpy as np
import pandas as pd
from typing import Any, Dict, List
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns

from finance_planning.repo_root import repo_path
from finance_planning.utilities import extract_yaml

naive_run = "naive_simulation"
baseline_run = "baseline_simulation"
conservative_run = "conservative_baseline_simulation"
markov_run = "markov_simulation"
semimarkov_run = "semimarkov_simulation"

simulation_list = [naive_run, baseline_run, conservative_run, markov_run, semimarkov_run]

def get_paths(experiment_id: str):
    paths = repo_path(__file__)
    root_path, log_path, results_path = paths.provide_paths(experiment_id)
    return root_path, log_path, results_path


def plotter(experiment_id: str):
    root_path, log_path, results_path = get_paths(experiment_id)
    
    
    md_path = results_path / f"summary.md"

    config_path = root_path / "config" / f"{experiment_id}.yaml"
    print(config_path)

    savings_plot_path = results_path / "savings_plot.png"
    fig_savings, ax_savings = plt.subplots(figsize=(10, 6))

    _401K_plot_path = results_path / "401K_plot.png"
    fig_401K, ax_401K = plt.subplots(figsize=(10, 6))

    equity_plot_path = results_path / "equity_plot.png"
    fig_equity, ax_equity = plt.subplots(figsize=(10, 6))

    portfolio_plot_path = results_path / "portfolio_plot.png"
    fig_portfolio, ax_portfolio = plt.subplots(figsize=(10, 6))


    for run_mode in simulation_list:
        file_path = log_path / f"{run_mode}.jsonl"

        
        df = pd.read_json(file_path, lines=True)
        
        sns.lineplot(data = df, x = "year", y = "savings_balance", label = run_mode, ax = ax_savings )
        ax_savings.set_xlabel("Year")
        ax_savings.set_ylabel("Savings Balance")
        ax_savings.set_title("Savings Balance Distribution")

        sns.lineplot(data = df, x = "year", y = "k401_balance", label = run_mode, ax = ax_401K )
        ax_401K.set_xlabel("Year")
        ax_401K.set_ylabel("401K Balance")
        ax_401K.set_title("401K Balance Distribution")

        sns.lineplot(data = df, x = "year", y = "stock_equity_balance", label = run_mode, ax = ax_equity )
        ax_equity.set_xlabel("Year")
        ax_equity.set_ylabel("Equity Balance")
        ax_equity.set_title("Equity Balance Distribution")

        sns.lineplot(data = df, x = "year", y = "portfolio_balance", label = run_mode, ax = ax_portfolio )
        ax_portfolio.set_xlabel("Year")
        ax_portfolio.set_ylabel("Portfolio Balance")
        ax_portfolio.set_title("Portfolio Balance Distribution")

    fig_savings.tight_layout()
    fig_savings.savefig(savings_plot_path, dpi=150, bbox_inches="tight")

    fig_401K.tight_layout()
    fig_401K.savefig(_401K_plot_path, dpi=150, bbox_inches="tight")

    fig_equity.tight_layout()
    fig_equity.savefig(equity_plot_path, dpi=150, bbox_inches="tight")

    fig_portfolio.tight_layout()
    fig_portfolio.savefig(portfolio_plot_path, dpi=150, bbox_inches="tight")

    lines = []
    lines.append(f"## Portfolio Balance Distribution")
    lines.append("")
    lines.append("![](./portfolio_plot.png) ")
    lines.append("")

    lines.append(f"## Savings Balance Distribution")
    lines.append("")
    lines.append("![](./savings_plot.png) ")
    lines.append("")

    lines.append(f"## 401K Balance Distribution")
    lines.append("")
    lines.append("![](./401K_plot.png) ")
    lines.append("")

    lines.append(f"## Equity Balance Distribution")
    lines.append("")
    lines.append("![](./equity_plot.png) ")
    lines.append("")
   

    if md_path.exists():
        old_text = md_path.read_text() + "\n"
        final_text = old_text + "\n".join(lines) + "\n"
    else:
        final_text =  "\n".join(lines) + "\n"


    # Combine old and new texts and write them back
    md_path.write_text( final_text, encoding="utf-8")

        
