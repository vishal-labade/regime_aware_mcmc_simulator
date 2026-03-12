import argparse
from pathlib import Path
import yaml
from typing import Any, Dict, List
import subprocess
import sys

from finance_planning.summary import sim_summary

from finance_planning.plotting import plotter


def main():
    # Parse Inputs
    run_name = "semimarkov_simulation"
    parser = argparse.ArgumentParser(description="Semi-Markov Simulation Run")
    parser.add_argument("--experiment", help=" Experiment_id", required=True)
    parser.add_argument("--python", default=sys.executable, help="Python executable to use")
    args = parser.parse_args()
    py = args.python

    naive_run = "naive_simulation"
    baseline_run = "baseline_simulation"
    conservative_run = "conservative_baseline_simulation"
    markov_run = "markov_simulation"
    semimarkov_run = "semimarkov_simulation"

    name="Cleanup"
    print(f"=============================================={name}==========================================================")
    
    cmd=[
                    py, "-m", "finance_planning.pre_run_cleanup",
                    "--experiment", args.experiment,
                ]
    
    print(cmd)
    
    subprocess.run( cmd, check=True)

  
    name="Baseline Simulation"
    print(f"=============================================={name}==========================================================")
    
    cmd=[
                    py, "-m", "finance_planning.baseline_simulation",
                    "--experiment", args.experiment,
                ]
    
    print(cmd)
    
    subprocess.run( cmd, check=True)
    sim_summary(args.experiment,baseline_run)

    name="Conservative Baseline Simulation"
    print(f"=============================================={name}==========================================================")
    
    cmd=[
                    py, "-m", "finance_planning.conservative_baseline_simulation",
                    "--experiment", args.experiment,
                ]
    
    print(cmd)

    
    subprocess.run( cmd, check=True)
    sim_summary(args.experiment,conservative_run)

    name="Naive Simulation"
    print(f"=============================================={name}==========================================================")
    
    cmd=[
                    py, "-m", "finance_planning.naive_simulation",
                    "--experiment", args.experiment,
                ]
    
    print(cmd)
    
    subprocess.run( cmd, check=True)
    sim_summary(args.experiment,naive_run)

    name="Markov Simulation"
    print(f"=============================================={name}==========================================================")
    
    cmd=[
                    py, "-m", "finance_planning.markov_simulation",
                    "--experiment", args.experiment,
                ]
    
    print(cmd)
    
    subprocess.run( cmd, check=True)

    sim_summary(args.experiment,markov_run)





    name="Semi-Markov Simulation"
    print(f"=============================================={name}==========================================================")
    
    cmd=[
                    py, "-m", "finance_planning.semi_markov_simulation",
                    "--experiment", args.experiment,
                ]
    
    print(cmd)
    
    subprocess.run( cmd, check=True)

    sim_summary(args.experiment,semimarkov_run)
    plotter(args.experiment)
    



if __name__ == "__main__":
    main()

    


