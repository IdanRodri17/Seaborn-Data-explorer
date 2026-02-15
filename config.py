import os
from pathlib import Path

# 2. Define constants for directory paths: BASE_DIR, STATIC_DIR, TEMPLATES_DIR, and PLOTS_DIR
BASE_DIR = Path(__file__).parent
STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"
PLOTS_DIR = STATIC_DIR / "plots"

# 3. Define a constant for the dataset name, which is read from an environment
#    variable "DATASET_NAME" with a default value of "titanic"
DATASET_NAME = os.getenv("DATASET_NAME", "titanic")
