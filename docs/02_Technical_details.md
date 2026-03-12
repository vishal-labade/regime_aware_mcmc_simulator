
# Technical Implementation Details

## Architecture

The system consists of four primary components:

1. Simulation Engines
2. Contribution Model
3. Logging System
4. Analysis and Visualization

### Simulation Engines

Each simulation module implements a different return model.

Common interface:

```
run_simulation(params)
```

All engines produce yearly wealth trajectories.

Modules:

- naive_simulation.py
- baseline_simulation.py
- conservative_baseline_simulation.py
- markov_simulation.py
- semi_markov_simulation.py

### Contributions

The `contributions.py` module handles yearly contributions.

Typical formula:

```
wealth_t = wealth_{t-1} * (1 + return_t) + contribution_t
```

Contribution policies may include:

- fixed annual savings
- salary‑based savings
- inflation adjusted savings

### Utilities

`utilities.py` contains helper functions such as:

- random return generation
- state sampling
- covariance operations
- simulation helpers

### Logging System

Experiments are logged using **JSONL** format.

Each line contains a record such as:

```
{
  "year": 10,
  "wealth": 250000,
  "state": "bull",
  "return": 0.12
}
```

Benefits:

- streaming writes
- scalable storage
- easy parsing

### Experiment Runner

The entry point:

```
run_experiment.py
```

Responsibilities:

1. Parse CLI arguments
2. Select simulation model
3. Run simulation
4. Write JSONL outputs
5. Generate summaries

### Summary Generation

The `summary.py` module computes:

- mean wealth trajectory
- percentile bands
- final balance statistics

### Plotting

`plotting.py` generates visualization such as:

Savings Balance Distribution over time.

Typical elements:

- mean trajectory
- confidence bands
- comparison across models
