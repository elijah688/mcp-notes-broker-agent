from pydantic import BaseModel
import uuid
from datetime import datetime
from typing import List


class Note(BaseModel):
    id: uuid.UUID | None
    title: str | None
    content: str | None
    created_at: datetime | None
    updated_at: datetime | None


class NoteQuery(BaseModel):
    query: str


class NotesList(BaseModel):
    notes: List[Note]
