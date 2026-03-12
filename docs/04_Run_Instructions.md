# Run Instructions

## Overview

This document explains how to run the pre-retirement wealth generation simulator from the command line and interpret the generated outputs.

## Prerequisites

You should have:

- Python 3.9+ installed
- A virtual environment created and activated
- Required Python dependencies installed
- The project source available locally

A typical setup looks like:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

If the project is packaged as a local module, install it in editable mode from the repository root:

```bash
pip install -e .
```

## Project Entry Point

The main experiment runner is:

```bash
python scripts/run_experiment.py --experiment <experiment_name>
```

Example:

```bash
python scripts/run_experiment.py --experiment experiment_1
```

Based on the uploaded runner, the script internally dispatches to a simulation module using:

```bash
python -m planning.baseline_simulation --experiment experiment_1
```

This means your package/module path must be importable from the current environment.

## Recommended Run Workflow

### 1. Activate the environment

```bash
source venv/bin/activate
```

### 2. Move to the repository root

Run commands from the top-level project directory so relative imports and module paths resolve correctly.

Example:

```bash
cd ~/path/to/finance_planning
```

### 3. Install the package if needed

If you encounter `ModuleNotFoundError`, install the package in editable mode:

```bash
pip install -e .
```

You usually do not need to rerun this every time you activate the virtual environment. You only need to rerun it if:

- package structure changed
- `pyproject.toml` or `setup.py` changed
- you recreated the virtual environment
- you moved to a fresh machine/environment

### 4. Run a simulation experiment

Example:

```bash
python scripts/run_experiment.py --experiment experiment_1
```

If your script defaults to the active Python interpreter, this will use the Python from the virtual environment.

You can also explicitly specify the interpreter:

```bash
python scripts/run_experiment.py --experiment experiment_1 --python $(which python)
```
#### 4.1 Setting up Experiment Configuratioin:

1. When running a new experiment it is recommended to make a copy of the `experiment_1` as a template. 
2. Also make sure that `experiment_id` field is set correctly and matches with YAML file name sans the extension.
3. The yearly savings have an upper bound capped via: `yearly_savings_threshold` parameter. Please relax it as required.
3. Current implementation ignores bonus component, but can be enabled by editing following lines:

```
      yearly_contributions['yearly_savings'] = yearly_savings
    # yearly_contributions['yearly_savings'] = yearly_savings + config['experiment_config']['annual_contributions']['bonus_leftover']
    # yearly_contributions['bonus_leftover'] = config['experiment_config']['annual_contributions']['bonus_leftover']

```


## Direct Module Execution

You may also run simulation modules directly for debugging.

Example:

```bash
python -m planning.baseline_simulation --experiment experiment_1
python -m planning.markov_simulation --experiment experiment_1
python -m planning.semi_markov_simulation --experiment experiment_1
```

Use this when you want to isolate whether an issue is in:

- the experiment wrapper
- the package import path
- the simulation module itself

## Expected Outputs

Depending on the simulation and reporting pipeline, the project may generate:

- JSONL logs for yearly or run-level simulation records
- CSV summaries for aggregated metrics
- Markdown summaries
- Plots such as `savings_plot.png`

Common uploaded outputs in this project include:

- `naive_simulation.jsonl`
- `baseline_simulation.jsonl`
- `conservative_baseline_simulation.jsonl`
- `markov_simulation.jsonl`
- `semimarkov_simulation.jsonl`
- `semimarkov_simulation.csv`
- `summary.md`

## What the Output Files Mean

### JSONL files
Each line is a JSON object. These files are useful for:

- incremental logging
- auditability
- replaying simulation results
- downstream aggregation

### CSV files
These are usually aggregated summaries, such as yearly statistics or final outcome summaries.

### Markdown reports
These are human-readable summaries of results.

### Plots
Plots compare the evolution of savings balances across simulation methods and may include uncertainty bands.

## Common Troubleshooting

### 1. `ModuleNotFoundError`
This usually means the package is not installed or the repo root is not on `PYTHONPATH`.

Try:

```bash
pip install -e .
```

Then rerun:

```bash
python scripts/run_experiment.py --experiment experiment_1
```

### 2. Wrong Python interpreter
Sometimes the script runs with a Python executable different from the active virtual environment.

Check:

```bash
which python
which python3
```

Then run:

```bash
python scripts/run_experiment.py --experiment experiment_1 --python $(which python)
```

### 3. Running from the wrong folder
If module imports fail, confirm that you are in the project root before running the command.

### 4. Editable install confusion
You do not need to run `pip install -e .` every time you reactivate the same environment. The install remains in that venv unless it is deleted or recreated.

## Suggested Minimal Run Sequence

```bash
cd ~/codebase/projects/finance_planning
source venv/bin/activate
pip install -e .
python scripts/run_experiment.py --experiment experiment_1
```

## Suggested Validation Checks

After a run completes, verify that:

- JSONL output files were created
- summary CSV or Markdown files were updated
- plots were written successfully
- no import or path errors occurred

## Reproducibility Tips

For reliable reruns:

- pin dependency versions
- keep experiment configs version controlled
- store outputs by experiment ID
- avoid overwriting prior simulation results unless intentional
- record random seeds when deterministic reproducibility is needed
