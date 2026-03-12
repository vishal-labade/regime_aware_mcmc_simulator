from typing import Any, Dict, List
from pathlib import Path
import yaml

def extract_yaml(config_path: Path) -> Dict[str, Any]:
    config = yaml.safe_load(config_path.read_text())
    return config