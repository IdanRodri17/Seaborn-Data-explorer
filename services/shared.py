from services.data_service import DataService
from services.analysis_service import AnalysisService
from services.ai_service import AIService

# Created ONCE — the single source of truth
data_service = DataService()
analysis_service = AnalysisService(data_service)
ai_service = AIService(data_service)
