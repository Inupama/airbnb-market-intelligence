from pathlib import Path
import logging
import pandas as pd
import yaml

logger = logging.getLogger(__name__)


def load_config(config_path: str = "config/config.yaml") -> dict:
    with open(config_path, "r", encoding="utf-8") as file:
        return yaml.safe_load(file)


def read_csv_file(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Required file was not found: {path}")

    logger.info("Reading %s", path)
    dataframe = pd.read_csv(path, low_memory=False)
    logger.info("Loaded %s rows and %s columns", *dataframe.shape)

    return dataframe


def ingest_all(config: dict) -> dict[str, pd.DataFrame]:
    raw_directory = Path(config["paths"]["raw_data"])

    datasets = {}

    for dataset_name, filename in config["files"].items():
        filepath = raw_directory / filename
        datasets[dataset_name] = read_csv_file(filepath)

    return datasets