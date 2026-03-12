from pathlib import Path
from dataclasses import dataclass
from typing import Optional


@dataclass
class repo_path:
    input: Path
    root_path :Optional[Path] = None
    log_path :Optional[Path] = None
    results_path :Optional[Path] = None

    


    def provide_paths(self, experiment_id):
        self.root_path = Path(self.input).resolve().parents[2]
        # print(type())

        self.log_path = (self.root_path / "logs" / f"{experiment_id}")

        self.results_path = (self.root_path / "results" / f"{experiment_id}")

        return self.root_path, self.log_path, self.results_path

    def make_dirs(self):
        self.log_path.mkdir(parents=True, exist_ok=True)
        self.results_path.mkdir(parents=True, exist_ok=True)




