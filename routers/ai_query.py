from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from services.data_service import DataService
from services.ai_service import AIService

router = APIRouter()
templates = Jinja2Templates(directory="templates")

data_service = DataService()
ai_service = AIService(data_service)


@router.get("/", response_class=HTMLResponse)
def ai_query_page(request: Request, query: str = "") -> HTMLResponse:
    """
    Handles both the empty form and submitted query.
    """
    result = None
    error_message = None

    if query:
        try:
            result = ai_service.ask(query)
        except ValueError as e:
            error_message = str(e)

    return templates.TemplateResponse(
        "ai_query.html",
        {
            "request": request,
            "query": query,
            "result": result,
            "error_message": error_message,
        },
    )
