# FILE: crudfunctions.py
# LOCATION: BACKEND/controllers/crud/crudfunctions.py
# WHY: Gives the learning API one simple place that creates, reads, updates, and deletes a record.
# WHAT: Defines the Pydantic shapes for a record and the four CRUD operations that use those shapes.
# HOW: Uses Pydantic and an in-memory dictionary. Input is a request body or a record id. Output is the saved record or a deletion message. The dictionary is cleared when the server process stops.
# WHEN: The CRUD routes call these functions for each /records request.
# WHERE: Called by BACKEND/routes/crud/crudfunctions.py. It does not call a model or a database.

from uuid import uuid4

from fastapi import HTTPException
from pydantic import BaseModel, field_validator

# The key is recordId. This is practice storage, not a database.
savedRecords = {}


def requireVisibleText(value: str) -> str:
    # Reject a blank title or blank text before it is stored.
    cleanedValue = value.strip()
    if len(cleanedValue) == 0:
        raise ValueError("This field needs visible text.")
    return cleanedValue


class RecordResponse(BaseModel):
    recordId: str
    recordTitle: str
    recordText: str


class CreateRecordRequest(BaseModel):
    recordTitle: str
    recordText: str

    @field_validator("recordTitle", "recordText")
    @classmethod
    def cleanRecordText(cls, value: str) -> str:
        return requireVisibleText(value)


def createRecord(recordRequest: CreateRecordRequest) -> RecordResponse:
    # A new id lets later requests find this exact record.
    recordId = str(uuid4())
    savedRecord = RecordResponse(
        recordId=recordId,
        recordTitle=recordRequest.recordTitle,
        recordText=recordRequest.recordText,
    )
    savedRecords[recordId] = savedRecord
    return savedRecord


def readRecords() -> list[RecordResponse]:
    # Return every record currently held in memory.
    return list(savedRecords.values())


def readRecord(recordId: str) -> RecordResponse:
    # A missing id is a normal miss, not a crash.
    savedRecord = savedRecords.get(recordId)
    if savedRecord is None:
        raise HTTPException(status_code=404, detail="That record was not found.")
    return savedRecord


class UpdateRecordRequest(BaseModel):
    recordTitle: str
    recordText: str

    @field_validator("recordTitle", "recordText")
    @classmethod
    def cleanRecordText(cls, value: str) -> str:
        return requireVisibleText(value)


def updateRecord(recordId: str, recordRequest: UpdateRecordRequest) -> RecordResponse:
    # Replace the title and text, but keep the same record id.
    if recordId not in savedRecords:
        raise HTTPException(status_code=404, detail="That record was not found.")
    updatedRecord = RecordResponse(
        recordId=recordId,
        recordTitle=recordRequest.recordTitle,
        recordText=recordRequest.recordText,
    )
    savedRecords[recordId] = updatedRecord
    return updatedRecord


def deleteRecord(recordId: str) -> dict:
    # Remove one record. The other records stay in memory.
    if recordId not in savedRecords:
        raise HTTPException(status_code=404, detail="That record was not found.")
    del savedRecords[recordId]
    return {"recordId": recordId, "message": "The record was deleted."}
