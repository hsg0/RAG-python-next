# FILE: main.py
# LOCATION: BACKEND/main.py
# WHY: Starts the sunnys RAG API so a browser or the frontend can reach the backend on this machine.
# WHAT: Creates the FastAPI application, allows browser requests during local development, serves a health message, and mounts the record routes.
# HOW: Uses FastAPI, uvicorn, and the shared MongoDB client. A GET request to / returns JSON: {"message": "Hello, World!"}. /records calls the CRUD router. Startup keeps trying the database, with a longer wait after each failure, until the connection works. That pool stays open. Then the API listens on port 4020. On shutdown it asks llm-config.py to release the language model.
# WHEN: Run this file directly while developing the backend.
# WHERE: This is the process entry point. Requests reach routes here, and those routes call controllers.

from contextlib import asynccontextmanager
import sys

from fastapi import FastAPI
import uvicorn
from fastapi.middleware.cors import CORSMiddleware

from routes.crud.crudfunctions import crudRouter
from config.configMongoDB.mongoDB import connectMongoClient


def releaseLoadedLanguageModel() -> None:
    # llm-config.py cannot be imported with a normal import because its filename contains a hyphen.
    # Find the module only if a model was loaded, then free its weights from the RTX 5060.
    for loadedModule in list(sys.modules.values()):
        moduleFile = getattr(loadedModule, "__file__", None)
        if not moduleFile or not str(moduleFile).endswith("llm-config.py"):
            continue
        releaseLanguageModel = getattr(loadedModule, "releaseLanguageModel", None)
        if releaseLanguageModel is not None:
            releaseLanguageModel()


@asynccontextmanager
async def applicationLifespan(app):
    # Startup does not load a model. Shutdown clears the one model that may be on the GPU.
    yield
    releaseLoadedLanguageModel()


app = FastAPI(lifespan=applicationLifespan)
app.include_router(crudRouter)

# A wildcard origin cannot be combined with credentials. Browsers reject that pair,
# and current Starlette raises an error at startup. Local development stays open
# by allowing every origin without credentials.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def readRoot():
    # Confirms the API process is running before document and chat routes exist.
    return {"message": "Hello, World!"}


if __name__ == "__main__":
    try:
        # This returns only after MongoDB answers. Failed attempts wait inside connectMongoClient().
        connectMongoClient()
    except ValueError as valueError:
        print(valueError)

    uvicorn.run(app, host="127.0.0.1", port=4020)
