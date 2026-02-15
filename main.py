from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from routers.home import router as home_router
from routers.questions import router as questions_router
from routers.data import router as data_router
from routers.ai_query import router as ai_query_router


app = FastAPI(title="Seaborn Web Explorer")

app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(home_router)
app.include_router(questions_router, prefix="/questions", tags=["Questions"])
app.include_router(data_router, prefix="/data", tags=["Data"])
app.include_router(ai_query_router, prefix="/ai", tags=["AI Query"])

print("The server was loaded successfully")

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
