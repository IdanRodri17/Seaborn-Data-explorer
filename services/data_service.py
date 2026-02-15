import pandas as pd
import seaborn as sns
from pathlib import Path


DATA_DIR = Path(__file__).parent.parent / "data"


class DataService:
    """Loads a Seaborn dataset once and provides access to the DataFrame."""

    VALID_DATASETS: set[str] = {"titanic", "tips", "planets"}

    def __init__(self, dataset_name: str = "titanic") -> None:
        """
        - Validate that dataset_name is in VALID_DATASETS
        - Store dataset_name in self._dataset_name
        - Call self._load_dataset() and store result in self._df
        """

        if dataset_name not in self.VALID_DATASETS:
            raise ValueError(
                f"Invalid dataset_name '{dataset_name}'. "
                f"Valid options are: {self.VALID_DATASETS}"
            )
        self._dataset_name = dataset_name
        self._df = self._load_dataset()

    def _load_dataset(self) -> pd.DataFrame:
        """
        Try loading from seaborn first (sns.load_dataset(self._dataset_name))
        If that fails (OSError), fall back to local CSV:
            csv_path = DATA_DIR / f"{self._dataset_name}.csv"
            pd.read_csv(csv_path)
        If both fail, raise FileNotFoundError

        HINT: Use try/except OSError for the seaborn attempt
              Use try/except FileNotFoundError for the CSV attempt
        """
        try:
            df = sns.load_dataset(self._dataset_name)
            if df is not None:
                return df
        except OSError:
            pass  # seaborn failed, try local CSV

        csv_path = DATA_DIR / f"{self._dataset_name}.csv"
        try:
            return pd.read_csv(csv_path)
        except FileNotFoundError:
            raise FileNotFoundError(f"Dataset '{self._dataset_name}' not available.")

    def get_df(self) -> pd.DataFrame:
        """
        Return a COPY of self._df (use .copy())
        Why? So nobody can accidentally modify our original data
        """
        return self._df.copy()

    @property
    def dataset_name(self) -> str:
        """Return self._dataset_name"""
        return self._dataset_name

    @property
    def columns(self) -> list[str]:
        """Return self._df.columns.tolist()"""
        return self._df.columns.tolist()

    @property
    def shape(self) -> tuple[int, int]:
        """Return self._df.shape"""
        return self._df.shape

    @property
    def dtypes_info(self) -> dict[str, str]:
        """
        Return a dict mapping column names to their data types as strings.
        HINT: Loop through self._df.dtypes.items()
              and convert each dtype to str
        """
        return {col: str(dtype) for col, dtype in self._df.dtypes.items()}
