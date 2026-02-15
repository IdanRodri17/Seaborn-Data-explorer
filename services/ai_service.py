"""
AIService - Connects to OpenAI API to interpret natural language
queries and safely execute them as pandas operations.

SAFETY: The AI returns structured JSON instructions, NOT code.
Our server then executes safe, predefined pandas operations.
"""

from pathlib import Path
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from openai import OpenAI, OpenAIError

from services.data_service import DataService

PLOTS_DIR: Path = Path(__file__).parent.parent / "static" / "plots"


class AIService:
    """Interprets natural language queries using OpenAI and executes safe pandas operations."""

    def __init__(self, data_service: DataService) -> None:
        """
        Args:
            data_service: The DataService instance for accessing the DataFrame.
        """
        self._data_service: DataService = data_service
        self._client: OpenAI = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        PLOTS_DIR.mkdir(parents=True, exist_ok=True)

        # Build the system prompt — this tells OpenAI about the dataset
        # and EXACTLY what JSON format to return
        columns_info: str = ", ".join(
            [f"{col} ({dtype})" for col, dtype in data_service.dtypes_info.items()]
        )

        self._system_prompt: str = f"""You are a data analysis assistant. 
The user has a dataset called '{data_service.dataset_name}' with these columns:
{columns_info}

The user will ask analysis questions in natural language.
You must respond with ONLY a valid JSON object (no markdown, no explanation) with these keys:

{{
    "target_column": "column name to analyze",
    "aggregation": "mean" | "sum" | "count" | "median" | "min" | "max",
    "group_by": "column name to group by" or null,
    "filter_column": "column to filter on" or null,
    "filter_op": "==" | "!=" | ">" | "<" | ">=" | "<=" or null,
    "filter_value": filter value or null,
    "plot_type": "bar" | "hist" | "line" | "pie",
    "title": "A descriptive title for the analysis",
    "explanation": "Brief explanation of what this analysis shows"
}}

Rules:
- Use ONLY columns that exist in the dataset
- Choose the most appropriate aggregation and plot type
- If the user asks about distribution, use "hist" plot_type and "count" aggregation
- filter_value should be a number for numeric columns, string for text columns
- Always provide a clear title and explanation
"""

    def ask(self, user_query: str) -> dict:
        """
        Main entry point: takes a natural language query and returns results.
        """
        instructions = self._get_ai_instructions(user_query)
        result_html, plot_filename = self._execute_instructions(instructions)
        return {
            "title": instructions["title"],
            "explanation": instructions["explanation"],
            "result_html": result_html,
            "plot_filename": plot_filename,
            "query_json": instructions,
        }

    def _get_ai_instructions(self, user_query: str) -> dict:
        """
        Send the query to OpenAI and parse the JSON response.
        """
        try:
            response = self._client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": self._system_prompt},
                    {"role": "user", "content": user_query},
                ],
                temperature=0.1,
            )
            ai_text = response.choices[0].message.content.strip()
            instructions = json.loads(ai_text)

            required_keys = ["target_column", "aggregation", "plot_type", "title"]
            for key in required_keys:
                if key not in instructions:
                    raise ValueError(f"Missing key in AI response: {key}")

            return instructions

        except json.JSONDecodeError:
            raise ValueError("AI returned invalid JSON.")
        except KeyError as e:
            raise ValueError(f"Missing key in AI response: {e}")
        except OpenAIError as e:
            raise ValueError(f"AI service error: {e}")

    def _execute_instructions(self, instructions: dict) -> tuple[str, str]:
        """
        Safely execute the AI's structured instructions using pandas.

        Returns HTML string of results and filename of generated plot.
        """
        df = self._data_service.get_df()

        target_column = instructions["target_column"]
        aggregation = instructions["aggregation"]
        group_by = instructions.get("group_by")
        filter_column = instructions.get("filter_column")
        filter_op = instructions.get("filter_op")
        filter_value = instructions.get("filter_value")
        plot_type = instructions["plot_type"]

        # Validate columns
        if target_column not in df.columns:
            raise ValueError(f"Invalid target_column: {target_column}")
        if group_by and group_by not in df.columns:
            raise ValueError(f"Invalid group_by column: {group_by}")
        if filter_column and filter_column not in df.columns:
            raise ValueError(f"Invalid filter_column: {filter_column}")

        # Apply filter
        if filter_column and filter_value is not None:
            if filter_op == "contains":
                df = df[
                    df[filter_column]
                    .astype(str)
                    .str.contains(str(filter_value), case=False, na=False)
                ]
            else:
                if pd.api.types.is_numeric_dtype(df[filter_column]):
                    compare_value = float(filter_value)
                else:
                    compare_value = str(filter_value)

                if filter_op == "==":
                    df = df[df[filter_column] == compare_value]
                elif filter_op == "!=":
                    df = df[df[filter_column] != compare_value]
                elif filter_op == ">":
                    df = df[df[filter_column] > compare_value]
                elif filter_op == "<":
                    df = df[df[filter_column] < compare_value]
                elif filter_op == ">=":
                    df = df[df[filter_column] >= compare_value]
                elif filter_op == "<=":
                    df = df[df[filter_column] <= compare_value]

        # Apply aggregation
        if group_by:
            result = df.groupby(group_by)[target_column].agg(aggregation)
            result_df = result.reset_index()
            result_df.columns = [group_by, f"{aggregation}({target_column})"]
            result_html = result_df.to_html(
                index=False, classes="result-table", border=0
            )
        else:
            agg_func = getattr(df[target_column].dropna(), aggregation)
            single_result = agg_func()
            result_html = (
                f"<p><strong>{instructions['title']}:</strong> {single_result:.2f}</p>"
            )

        # Generate plot
        plot_filename = "ai_query_result.png"
        fig, ax = plt.subplots(figsize=(10, 6))

        if plot_type == "bar" and group_by:
            ax.bar(
                result_df[group_by].astype(str),
                result_df[f"{aggregation}({target_column})"],
            )
        elif plot_type == "hist":
            ax.hist(
                df[target_column].dropna(), bins=25, color="#3498db", edgecolor="white"
            )
        elif plot_type == "line" and group_by:
            ax.plot(
                result_df[group_by].astype(str),
                result_df[f"{aggregation}({target_column})"],
                marker="o",
            )
        elif plot_type == "pie" and group_by:
            ax.pie(
                result_df[f"{aggregation}({target_column})"],
                labels=result_df[group_by].astype(str),
                autopct="%1.1f%%",
            )

        ax.set_title(instructions["title"])

        self._save_plot(fig, plot_filename)
        return result_html, plot_filename

    def _save_plot(self, fig: plt.Figure, filename: str) -> None:
        """Save plot and close figure — same as AnalysisService."""
        fig.tight_layout()
        fig.savefig(
            PLOTS_DIR / filename, dpi=150, bbox_inches="tight", facecolor="white"
        )
        plt.close(fig)
