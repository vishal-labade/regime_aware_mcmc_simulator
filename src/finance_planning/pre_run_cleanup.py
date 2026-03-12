from pathlib import Path
import shutil
import argparse

from finance_planning.repo_root import repo_path
from finance_planning.utilities import extract_yaml


def get_paths(experiment_id: str):
    paths = repo_path(__file__)
    root_path, log_path, results_path = paths.provide_paths(experiment_id)
    return root_path, log_path, results_path

def main():

    parser = argparse.ArgumentParser(description="Cleanup")
    parser.add_argument("--experiment", help=" Experiment_id", required=True)
    args = parser.parse_args()

    root_path, log_path, results_path = get_paths(args.experiment)
    

    if log_path.exists() and log_path.is_dir():
        shutil.rmtree(log_path)
    
    if results_path.exists() and results_path.is_dir():
        shutil.rmtree(results_path)


if __name__ == "__main__":
    main()