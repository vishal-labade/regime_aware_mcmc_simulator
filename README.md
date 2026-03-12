
# Regime-Aware Monte Carlo Retirement Simulator

## Overview
This project simulates wealth accumulation during the pre‑retirement phase using multiple financial return models. 
The goal is to compare deterministic and stochastic approaches to long‑term portfolio growth.

The simulator evaluates how savings evolve over time under different market assumptions, including regime‑switching models.

## Simulation Models

### 1. Baseline Simulation
Assumes a constant annual compound growth rate (CAGR).  
No volatility or regime effects are modeled.

### 2. Conservative Baseline Simulation
Same as baseline but with lower CAGR assumptions.


### 3. Naive Simulation
Uses normally distributed yearly returns with specified mean and standard deviation.


### 4. Markov Regime Simulation
Market states follow a Markov chain.  
Possible states may include:

- Bull
- Normal
- Stagnation
- Crisis

Transition probabilities determine the likelihood of switching states.

Each state has its own return distribution.

### 5. Semi‑Markov Simulation
Extends the Markov model by modeling **state duration**.

Example:
- Bull markets last longer on average
- Crisis states may persist for several years

This produces more realistic long‑term market cycles.

## Model Comparison:

| Model        | Return Type            | Regimes | Volatility | Correlations |
| ------------ | ---------------------- | ------- | ---------- | ------------ |
| Baseline     | constant CAGR          | ❌       | ❌          | ❌            |
| Conservative | lower CAGR             | ❌       | ❌          | ❌            |
| Naive        | Normal distribution    | ❌       | ✔          | ❌            |
| Markov       | regime switching       | ✔       | ✔          | ✔            |
| Semi-Markov  | duration-aware regimes | ✔       | ✔          | ✔            |


## Inputs

Typical inputs include:

- Initial savings
- Annual contribution
- Time horizon (years)
- Return distribution parameters
- Transition probabilities
- Number of Monte Carlo runs

## Outputs

The simulator produces:

- Annual wealth paths
- Distribution of final balances
- JSONL experiment logs
- CSV summaries
- Visualization plots

Example output plot: `savings_plot.png`

## Running Experiments

Example:

```
python scripts/run_experiment.py --experiment experiment_1
```

Outputs will be stored in the results directory.

## Repository Structure

```
.
├── config
│   ├── contributions.yaml
│   ├── expenses.yaml
│   ├── experiment_1.yaml
│   └── portfolio_variance.yaml
├── docs
│   ├── 02_Technical_details.md
│   ├── 03_Mathematical_Foundations.md
│   ├── 04_Run_Instructions.md
│   ├── 05_ASCII_Architecture.txt
│   └── design.md
├── logs
│   └── experiment_1
│       ├── baseline_simulation.jsonl
│       ├── conservative_baseline_simulation.jsonl
│       ├── markov_simulation.jsonl
│       ├── naive_simulation.jsonl
│       └── semimarkov_simulation.jsonl
├── pyproject.toml
├── README.md
├── results
│   └── experiment_1
│       ├── 401K_plot.png
│       ├── baseline_simulation.csv
│       ├── conservative_baseline_simulation.csv
│       ├── equity_plot.png
│       ├── markov_simulation.csv
│       ├── naive_simulation.csv
│       ├── portfolio_plot.png
│       ├── savings_plot.png
│       ├── semimarkov_simulation.csv
│       └── summary.md
├── scripts
│   └── run_experiment.py
└── src
    ├── finance_planning
    │   ├── baseline_simulation.py
    │   ├── conservative_baseline_simulation.py
    │   ├── contributions.py
    │   ├── __init__.py
    │   ├── logging_jsonl.py
    │   ├── markov_simulation.py
    │   ├── naive_simulation.py
    │   ├── plotting.py
    │   ├── pre_run_cleanup.py
    │   ├── repo_root.py
    │   ├── semi_markov_simulation.py
    │   ├── summary.py
    │   └── utilities.py
    └── finance_planning.egg-info
        ├── dependency_links.txt
        ├── PKG-INFO
        ├── requires.txt
        ├── SOURCES.txt
        └── top_level.txt


```

## Motivation

Traditional retirement calculators assume constant returns.  
Real markets behave differently:

- Volatility changes
- Crises occur
- Bull markets cluster

This simulator allows exploration of **regime‑aware retirement planning**.



## Architecture Diagram:
![alt text](image-1.png)