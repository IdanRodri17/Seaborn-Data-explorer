from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from services.data_service import DataService
import pandas as pd

router = APIRouter()
templates = Jinja2Templates(directory="templates")

data_service = DataService()


@router.get("/", response_class=HTMLResponse)
def get_data(
    request: Request,
    cols: str = "",
    filter_col: str = "",
    op: str = "==",
    value: str = "",
    limit: int = 20,
) -> HTMLResponse:
    """
    Handle both the empty form and submitted form.

    TRY WRITING THE LOGIC YOURSELF:

    1. table_html = None, error_message = None
    2. df = data_service.get_df()
    3. is_submitted = cols != "" or filter_col != ""

    4. If submitted (inside try/except):
       a) Column selection:
          - Split cols by comma, strip whitespace
          - Validate each exists in df.columns
          - df = df[selected_cols]

       b) Filter (if filter_col and value are not empty):
          - if op == "contains":
              df = df[df[filter_col].astype(str).str.contains(value, case=False, na=False)]
          - else:
              if pd.api.types.is_numeric_dtype(df[filter_col]):
                  compare_value = float(value)
              else:
                  compare_value = value
              then apply: ==, !=, >, <, >=, <=

       c) df = df.head(limit)
       d) table_html = df.to_html(index=False, classes="result-table", border=0)

       except ValueError: error_message = "Invalid filter value..."
       except KeyError as e: error_message = f"Column not found: {e}"

    5. Return template with everything
    """
    table_html = None
    error_message = None
    df = data_service.get_df()
    is_submitted = cols != "" or filter_col != ""

    if is_submitted:
        try:
            # Column selection
            if cols:
                selected_cols = [col.strip() for col in cols.split(",")]
                for col in selected_cols:
                    if col not in df.columns:
                        raise KeyError(col)
                df = df[selected_cols]

            # Filtering
            if filter_col and value:
                if op == "contains":
                    df = df[
                        df[filter_col]
                        .astype(str)
                        .str.contains(value, case=False, na=False)
                    ]
                else:
                    if pd.api.types.is_numeric_dtype(df[filter_col]):
                        compare_value = float(value)
                    else:
                        compare_value = value

                    if op == "==":
                        df = df[df[filter_col] == compare_value]
                    elif op == "!=":
                        df = df[df[filter_col] != compare_value]
                    elif op == ">":
                        df = df[df[filter_col] > compare_value]
                    elif op == "<":
                        df = df[df[filter_col] < compare_value]
                    elif op == ">=":
                        df = df[df[filter_col] >= compare_value]
                    elif op == "<=":
                        df = df[df[filter_col] <= compare_value]

            # Limit results
            df = df.head(limit)

            table_html = df.to_html(index=False, classes="result-table", border=0)

        except ValueError:
            error_message = (
                "Invalid filter value. Please enter a number for numeric columns."
            )
        except KeyError as e:
            error_message = f"Column not found: {e}"

    return templates.TemplateResponse(
        "data.html",
        {
            "request": request,
            "columns": data_service.columns,
            "cols": cols,
            "filter_col": filter_col,
            "op": op,
            "value": value,
            "limit": limit,
            "table_html": table_html,
            "error_message": error_message,
        },
    )
