# EXPERIMENT_CONFIG.md

Below is a GitHub-ready `EXPERIMENT_CONFIG.md` documenting the configuration used in your experiment. It explains every section of your YAML so someone reading the repo understands how the simulation is parameterized.

You can copy this directly into your repo.

---

# Experiment Configuration

This document describes the configuration parameters used for the **wealth simulation experiments**.

Configuration files are stored under:

```text
config/<experiment_id>.yaml
```

Example:

```text
config/experiment_1.yaml
```

The configuration controls:

- simulation horizon
- number of Monte-Carlo runs
- household finances
- portfolio assumptions
- regime behavior
- correlations

Example configuration file:

```yaml
experiment_id: experiment_1

simulations_n: 5000
years_n: 20
seed: 42
yearly_savings_threshold: 100000

experiment_config:
  annual_contributions:
    self_401K: 2000
    spouse_401K: 2000
    excess_401K: 10000
    employer_401K: 2000
    bonus_leftover: 2000

  salaries:
    self_salary: 2000
    spouse_salary: 2000

  one_time:
    index_fund: 2000
    stocks: 2000
    self_401K: 2000
    spouse_401K: 2000

  monthly_expenses:
    rent: 350
    electricity: 20
    phone: 15
    internet: 10
    car_insurance: 20
    car_payment: 100
    car_gas: 20
    cleaning: 20
    grocery: 20
    medical: 10
    discretionary: 10

  baseline_ror:
    conservative:
      sp500: 0.06
      equity: 0.08
      401K: 0.055

    base:
      sp500: 0.07
      equity: 0.1
      401K: 0.065

  portfolio_variance:
    sp500:
      mean: 0.08
      std: 0.18

    equity:
      mean: 0.09
      std: 0.22

    401K:
      mean: 0.08
      std: 0.145

  regimes:
    normal:
      sp500:
        mean: 0.08
        std: 0.18

      equity:
        mean: 0.09
        std: 0.22

      401K:
        mean: 0.08
        std: 0.145

    bull:
      sp500:
        mean: 0.14
        std: 0.13

      equity:
        mean: 0.18
        std: 0.17

      401K:
        mean: 0.11
        std: 0.11

    stagnation:
      sp500:
        mean: 0.02
        std: 0.14

      equity:
        mean: 0.03
        std: 0.18

      401K:
        mean: 0.03
        std: 0.11

    crisis:
      sp500:
        mean: -0.22
        std: 0.36

      equity:
        mean: -0.35
        std: 0.50

      401K:
        mean: -0.12
        std: 0.25

  correlations:
    sp500_401K: 0.55
    sp500_equity: 0.75
    401K_equity: 0.45
```

---

# 1. Global Experiment Parameters

These parameters define how the simulation runs.

| Parameter | Description |
|---|---|
| `experiment_id` | Unique identifier for the experiment |
| `simulations_n` | Number of Monte Carlo simulations |
| `years_n` | Simulation time horizon |
| `seed` | Random seed for reproducibility |
| `yearly_savings_threshold` | Maximum yearly savings allowed |

Example:

```yaml
experiment_id: experiment_1
simulations_n: 5000
years_n: 20
seed: 42
yearly_savings_threshold: 100000
```

Meaning:

- Run **5000 Monte Carlo simulations**
- Simulate **20 years**
- Ensure deterministic results with seed **42**

---

# 2. Contribution Configuration

Defines how money flows into the portfolio.

```text
experiment_config.annual_contributions
```

| Field | Description |
|---|---|
| `self_401K` | Personal annual 401K contribution |
| `spouse_401K` | Spouse 401K contribution |
| `excess_401K` | Additional retirement savings |
| `employer_401K` | Employer match |
| `bonus_leftover` | Extra savings from bonuses |

Example:

```yaml
annual_contributions:
  self_401K: 2000
  spouse_401K: 2000
  excess_401K: 10000
  employer_401K: 2000
  bonus_leftover: 2000
```

Total yearly retirement contributions are aggregated in the simulator.

---

# 3. Household Income

Defines household income sources.

```text
experiment_config.salaries
```

| Field | Description |
|---|---|
| `self_salary` | Primary salary |
| `spouse_salary` | Secondary salary |

Example:

```yaml
salaries:
  self_salary: 2000
  spouse_salary: 2000
```

These values are used to determine **monthly savings capacity**.

---

# 4. One-Time Portfolio Initialization

Defines starting balances.

```text
experiment_config.one_time
```

| Field | Description |
|---|---|
| `index_fund` | Initial index fund investment |
| `stocks` | Initial individual stock investment |
| `self_401K` | Initial personal retirement balance |
| `spouse_401K` | Initial spouse retirement balance |

Example:

```yaml
one_time:
  index_fund: 2000
  stocks: 2000
  self_401K: 2000
  spouse_401K: 2000
```

---

# 5. Monthly Expenses

Used to determine **available savings**.

```text
experiment_config.monthly_expenses
```

Example:

```yaml
monthly_expenses:
  rent: 350
  electricity: 20
  phone: 15
  internet: 10
  car_insurance: 20
  car_payment: 100
  car_gas: 20
  cleaning: 20
  grocery: 20
  medical: 10
  discretionary: 10
```

Savings are computed as:

```text
monthly_savings = salaries - expenses
```

and capped by:

```text
yearly_savings_threshold
```

---

# 6. Baseline Rate-of-Return Assumptions

Used by **Baseline** and **Conservative Baseline** simulations.

```text
experiment_config.baseline_ror
```

## Base Scenario

```yaml
base:
  sp500: 0.07
  equity: 0.10
  401K: 0.065
```

## Conservative Scenario

```yaml
conservative:
  sp500: 0.06
  equity: 0.08
  401K: 0.055
```

Interpretation:

| Portfolio | Expected Return |
|---|---|
| S&P500 | 6–7% |
| Equity | 8–10% |
| 401K | 5.5–6.5% |

---

# 7. Portfolio Variance Assumptions

Used in **Naive Simulation** (stochastic model).

```text
experiment_config.portfolio_variance
```

| Asset | Mean | Std Dev |
|---|---|---|
| SP500 | 8% | 18% |
| Equity | 9% | 22% |
| 401K | 8% | 14.5% |

Example:

```yaml
sp500:
  mean: 0.08
  std: 0.18
```

Returns are sampled from:

```text
Normal(mean, std)
```

---

# 8. Market Regimes

Used in **Markov** and **Semi-Markov** simulations.

```text
experiment_config.regimes
```

Four regimes are modeled:

| Regime | Description |
|---|---|
| Bull | strong growth |
| Normal | typical market |
| Stagnation | low growth |
| Crisis | market crash |

Example:

### Bull Market

```text
sp500 mean: 14%
equity mean: 18%
401K mean: 11%
```

### Crisis

```text
sp500 mean: -22%
equity mean: -35%
401K mean: -12%
```

Each regime also specifies **volatility**.

---

# 9. Asset Correlations

Used in **Markov simulations** with correlated asset returns.

```text
experiment_config.correlations
```

Example:

```yaml
correlations:
  sp500_401K: 0.55
  sp500_equity: 0.75
  401K_equity: 0.45
```

These values are used to construct a **covariance matrix** for multivariate sampling.

---

# 10. Simulation Models Using the Configuration

The experiment configuration feeds five simulation engines:

| Simulation | Behavior |
|---|---|
| **Baseline Simulation** | constant CAGR |
| **Conservative Simulation** | lower CAGR |
| **Naive Simulation** | normal distribution returns |
| **Markov Simulation** | regime switching |
| **Semi-Markov Simulation** | regime switching with duration effects |

---

# 11. Output Produced

Running the experiment generates:

```text
logs/
    baseline_simulation.jsonl
    naive_simulation.jsonl
    markov_simulation.jsonl
    semimarkov_simulation.jsonl

results/
    summary.md
    *.csv
    plots/
```

Outputs include:

- simulation logs
- summary statistics
- confidence intervals
- balance trajectory plots

---

# 12. Example Experiment Run

```bash
python -m finance_planning.run_experiment \
    --experiment experiment_1
```

This will execute all simulation engines sequentially and produce final reports.

# Experiment Configuration:

![alt text](image.png)