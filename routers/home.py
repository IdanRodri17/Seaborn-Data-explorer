from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from services.data_service import DataService

router = APIRouter()
templates = Jinja2Templates(directory="templates")

# Import the service directly — no init() needed
data_service = DataService()


@router.get("/", response_class=HTMLResponse)
def home(request: Request) -> HTMLResponse:
    """Render the home page with dataset info."""
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "dataset_name": data_service.dataset_name,
            "rows": data_service.shape[0],
            "cols": data_service.shape[1],
            "columns": data_service.columns,
        },
    )
