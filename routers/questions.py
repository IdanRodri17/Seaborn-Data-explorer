from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from services.data_service import DataService
from services.analysis_service import AnalysisService

router = APIRouter()
templates = Jinja2Templates(directory="templates")

data_service = DataService()
analysis_service = AnalysisService(data_service)


@router.get("/", response_class=HTMLResponse)
def questions_page(request: Request) -> HTMLResponse:
    """Show questions page with no question selected."""
    return templates.TemplateResponse(
        "questions.html",
        {
            "request": request,
            "questions": analysis_service.get_questions_list(),
            "result": None,
        },
    )


@router.get("/{question_id}", response_class=HTMLResponse)
def question_detail(request: Request, question_id: int) -> HTMLResponse:
    """Run a specific question and show results."""
    error_message = None
    try:
        result = analysis_service.run_question(question_id)
    except ValueError as e:
        result = None
        error_message = f"Invalid question ID: {question_id}"

    return templates.TemplateResponse(
        "questions.html",
        {
            "request": request,
            "questions": analysis_service.get_questions_list(),
            "result": result,
            "selected_id": question_id,
            "error_message": error_message,
        },
    )
