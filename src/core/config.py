from pathlib import Path

import yaml


class Config:
    @staticmethod
    def load(path: str | Path) -> dict:
        """
        Load a YAML configuration file safely.

        :param path: Path to YAML file
        :return: Parsed configuration dictionary
        """
        path = Path(path)

        if not path.exists():
            raise FileNotFoundError(f"Config file not found: {path}")

        with path.open("r", encoding="utf-8") as f:
            try:
                return yaml.safe_load(f)
            except yaml.YAMLError as e:
                raise ValueError(f"Invalid YAML format in {path}") from e
