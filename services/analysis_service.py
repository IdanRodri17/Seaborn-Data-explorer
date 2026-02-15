from pathlib import Path
import matplotlib

matplotlib.use("Agg")  # non-interactive backend for servers
import matplotlib.pyplot as plt
import pandas as pd
from services.data_service import DataService


class AnalysisService:
    """Runs predefined analysis questions on the Titanic dataset."""

    # Metadata for all 5 questions
    QUESTIONS: dict[int, dict[str, str]] = {
        1: {
            "title": "Survival Rate Overall",
            "description": "What percentage of passengers survived?",
        },
        2: {
            "title": "Survival Rate by Sex",
            "description": "How did survival rates differ between male and female?",
        },
        3: {
            "title": "Survival Rate by Passenger Class",
            "description": "Did wealthier passengers survive more?",
        },
        4: {
            "title": "Age Distribution of Passengers",
            "description": "What was the age profile? (missing values excluded)",
        },
        5: {
            "title": "Embarkation Port Counts",
            "description": "How many passengers boarded at each port?",
        },
    }

    def __init__(self, data_service: DataService) -> None:
        """
        - Store data_service in self._data_service
        - Create PLOTS_DIR if it doesn't exist
        - Create self._handlers dict mapping question IDs to methods:
          {1: self._question_survival_overall, 2: self._question_survival_by_sex, ...}
        """
        self._data_service = data_service
        self._plots_dir = Path(__file__).parent.parent / "static" / "plots"
        self._plots_dir.mkdir(parents=True, exist_ok=True)
        self._handlers = {
            1: self._question_survival_overall,
            2: self._question_survival_by_sex,
            3: self._question_survival_by_class,
            4: self._question_age_distribution,
            5: self._question_embarked_counts,
        }

    def get_questions_list(self) -> list[dict]:
        """
        Return a list of dicts with 'id', 'title', 'description' for each question.
        HINT: Loop through self.QUESTIONS.items()
        """
        return [
            {
                "id": q_id,
                "title": q_info["title"],
                "description": q_info["description"],
            }
            for q_id, q_info in self.QUESTIONS.items()
        ]

    def run_question(self, question_id: int) -> dict[str, str]:
        """
        1. Check if question_id is in self._handlers (raise ValueError if not)
        2. Get the handler method from self._handlers[question_id]
        3. Call it → returns (result_html, plot_filename)
        4. Return a dict with keys: title, description, result_html, plot_filename
        """
        if question_id not in self._handlers:
            raise ValueError(
                f"Invalid question_id {question_id}. Valid IDs: {list(self._handlers.keys())}"
            )
        handler = self._handlers[question_id]
        result_html, plot_filename = handler()
        return {
            "title": self.QUESTIONS[question_id]["title"],
            "description": self.QUESTIONS[question_id]["description"],
            "result_html": result_html,
            "plot_filename": plot_filename,
        }

    # ──── Helper method ────

    def _save_plot(self, fig: plt.Figure, filename: str) -> None:
        """
        - fig.tight_layout()
        - fig.savefig(PLOTS_DIR / filename, dpi=150, bbox_inches="tight", facecolor="white")
        - plt.close(fig)     ← IMPORTANT: frees memory!
        """
        fig.tight_layout()
        fig.savefig(
            self._plots_dir / filename, dpi=150, bbox_inches="tight", facecolor="white"
        )
        plt.close(fig)

    # ──── The 5 Question Methods ────
    # Each one follows the SAME pattern:
    #   1. df = self._data_service.get_df()
    #   2. Compute answer with pandas
    #   3. Build result_html string (HTML formatted answer)
    #   4. Create plot with matplotlib
    #   5. self._save_plot(fig, filename)
    #   6. return (result_html, plot_filename)

    def _question_survival_overall(self) -> tuple[str, str]:
        """
        Q1: Overall survival rate
        """
        df = self._data_service.get_df()
        survival_rate = df["survived"].mean() * 100
        survived_count = int(df["survived"].sum())
        total = len(df)

        fig, ax = plt.subplots(figsize=(8, 5))
        ax.bar(
            ["Did Not Survive", "Survived"],
            [total - survived_count, survived_count],
            color=["#e74c3c", "#2ecc71"],
        )
        ax.set_title("Titanic: Overall Survival")
        ax.set_ylabel("Number of Passengers")

        plotfile = "question_1_overall_survival.png"

        self._save_plot(fig, plotfile)

        died_count = total - survived_count
        result_html = (
            f"<p>Out of <strong>{total}</strong> passengers:</p>"
            f"<p><strong>{survived_count}</strong> survived ({survival_rate:.1f}%)</p>"
            f"<p><strong>{died_count}</strong> did not survive ({100 - survival_rate:.1f}%)</p>"
        )
        return result_html, plotfile

    def _question_survival_by_sex(self) -> tuple[str, str]:
        """
        Q2: Survival rate by sex
        """
        df = self._data_service.get_df()
        survival_by_sex = (
            df.groupby("sex")["survived"].agg(["mean", "count", "sum"]).reset_index()
        )
        survival_by_sex.columns = ["Sex", "Survival Rate", "Total", "Survived"]
        survival_by_sex["Survival Rate"] = (
            survival_by_sex["Survival Rate"] * 100
        ).round(1)

        fig, ax = plt.subplots(figsize=(8, 5))
        ax.bar(
            survival_by_sex["Sex"],
            survival_by_sex["Survival Rate"],
            color=["#3498db", "#e67e22"],
        )
        ax.set_ylim(0, 100)
        ax.set_title("Titanic: Survival Rate by Sex")
        ax.set_ylabel("Survival Rate (%)")

        plotfile = "question_2_survival_by_sex.png"

        self._save_plot(fig, plotfile)
        return (
            survival_by_sex.to_html(index=False, classes="result-table", border=0),
            plotfile,
        )

    def _question_survival_by_class(self) -> tuple[str, str]:
        """
        Q3: Survival rate by passenger class
        """
        df = self._data_service.get_df()
        survival_by_class = (
            df.groupby("pclass")["survived"].agg(["mean", "count", "sum"]).reset_index()
        )
        survival_by_class.columns = ["Class", "Survival Rate", "Total", "Survived"]
        survival_by_class["Survival Rate"] = (
            survival_by_class["Survival Rate"] * 100
        ).round(1)
        class_mapping = {1: "1st Class", 2: "2nd Class", 3: "3rd Class"}
        survival_by_class["Class"] = survival_by_class["Class"].map(class_mapping)

        fig, ax = plt.subplots(figsize=(8, 5))
        ax.bar(
            survival_by_class["Class"],
            survival_by_class["Survival Rate"],
            color=["#1abc9c", "#f39c12", "#c0392b"],
        )
        ax.set_ylim(0, 100)
        ax.set_title("Titanic: Survival Rate by Passenger Class")
        ax.set_ylabel("Survival Rate (%)")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        plotfile = "question_3_survival_by_class.png"
        self._save_plot(fig, plotfile)
        return (
            survival_by_class.to_html(index=False, classes="result-table", border=0),
            plotfile,
        )

    def _question_age_distribution(self) -> tuple[str, str]:
        """
        Q4: Age distribution
        """
        df = self._data_service.get_df()
        ages = df["age"].dropna()
        missing_count = int(df["age"].isna().sum())
        mean_age = ages.mean()
        median_age = ages.median()
        min_age = ages.min()
        max_age = ages.max()

        fig, ax = plt.subplots(figsize=(8, 5))
        ax.hist(ages, bins=30, color="#3498db", edgecolor="white")
        ax.axvline(
            mean_age, color="#e74c3c", linestyle="--", label=f"Mean: {mean_age:.1f}"
        )
        ax.axvline(
            median_age,
            color="#2ecc71",
            linestyle="--",
            label=f"Median: {median_age:.1f}",
        )
        ax.legend()

        ax.set_title("Titanic: Age Distribution of Passengers")
        ax.set_xlabel("Age")

        plotfile = "question_4_age_distribution.png"
        self._save_plot(fig, plotfile)

        return_html = (
            f"<p>Age statistics (excluding {missing_count} missing values):</p>"
            f"<ul>"
            f"<li>Mean Age: <strong>{mean_age:.1f}</strong></li>"
            f"<li>Median Age: <strong>{median_age:.1f}</strong></li>"
            f"<li>Min Age: <strong>{min_age:.1f}</strong></li>"
            f"<li>Max Age: <strong>{max_age:.1f}</strong></li>"
            f"</ul>"
        )

        return return_html, plotfile

    def _question_embarked_counts(self) -> tuple[str, str]:
        """
        Q5: Passengers per embarkation port

        PANDAS HINTS:
          embarked_counts = df["embark_town"].dropna().value_counts().reset_index()
          embarked_counts.columns = ["Port", "Passengers"]

        RESULT_HTML:
          embarked_counts.to_html(index=False, classes="result-table", border=0)

        PLOT: bar chart with port names on x-axis
        """
        df = self._data_service.get_df()
        embarked_counts = df["embark_town"].dropna().value_counts().reset_index()
        embarked_counts.columns = ["Port", "Passengers"]
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.bar(embarked_counts["Port"], embarked_counts["Passengers"], color="#9b59b6")
        ax.set_title("Titanic: Passengers per Embarkation Port")
        ax.set_ylabel("Number of Passengers")
        ax.set_xlabel("Embarkation Port")

        filename = "question_5_embarked_counts.png"
        self._save_plot(fig, filename)

        return (
            embarked_counts.to_html(index=False, classes="result-table", border=0),
            filename,
        )
