# FILE: crudfunctions.py
# LOCATION: BACKEND/routes/crud/crudfunctions.py
# WHY: Turns HTTP requests for records into calls to the CRUD controller.
# WHAT: Exposes create, read, update, and delete routes for /records.
# HOW: Uses a FastAPI router. Input is the JSON body or the record id in the URL. Output is the controller result.
# WHEN: A client calls /records while the API is running.
# WHERE: Included by BACKEND/main.py. It calls BACKEND/controllers/crud/crudfunctions.py and does not store records itself.

from fastapi import APIRouter, status

from controllers.crud.crudfunctions import (
    RecordResponse,
    createRecord,
    deleteRecord,
    readRecord,
    readRecords,
    updateRecord,
)


crudRouter = APIRouter(
    prefix="/records",
    tags=["Records"],
)


crudRouter.post(
    "",
    status_code=status.HTTP_201_CREATED,
    response_model=RecordResponse,
)(createRecord)


crudRouter.get(
    "",
    status_code=status.HTTP_200_OK,
    response_model=list[RecordResponse],
)(readRecords)


crudRouter.get(
    "/{recordId}",
    status_code=status.HTTP_200_OK,
    response_model=RecordResponse,
)(readRecord)


crudRouter.put(
    "/{recordId}",
    status_code=status.HTTP_200_OK,
    response_model=RecordResponse,
)(updateRecord)


crudRouter.delete(
    "/{recordId}",
    status_code=status.HTTP_200_OK,
)(deleteRecord)
