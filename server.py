import os
import uuid
from datetime import datetime, timezone
from fastmcp import FastMCP
from fastapi import FastAPI
import uvicorn
from dotenv import load_dotenv

from src.db.db import Database, Note

load_dotenv()
DSN = os.getenv("POSTGRES_DSN", "")

db = Database(dsn=DSN)

# Create MCP server
mcp = FastMCP("Notes Tools")


@mcp.tool
def upsert_notes(notes: list[Note]) -> list[Note]:
    """
    Upsert multiple notes at once.

    Args:
        notes: A list of dicts, each containing:
            - id (optional, str UUID; if missing, a new UUID is generated)
            - title (str)
            - content (str)
            - created_at (optional, datetime)
            - updated_at (optional, datetime)
    when you wanna create a new item leave id blank, it will be filled up for u
    when you wanna update an item, make sure u supply an id that exists
    the timestamps will be managed for you, so don't bother setting them
    
    Returns:
        List of the Note records that were created or updated in the database.
        That is the new Note record view in the database.

    Notes for LLM Agent:
        - Use this to add new notes or update existing ones.
        - If multiple notes have the same id in the list, don't worry, only the last one will be kept.
    """
    note_objs = []
    for note in notes:
        now = datetime.now(timezone.utc)
        note_objs.append(
            Note(
                id=note.id or uuid.uuid4(),
                title=note.title,
                content=note.content,
                created_at=note.created_at or now,
                updated_at=now,
            )
        )
    return db.upsert_notes(note_objs)


@mcp.tool
def get_notes_by_ids(ids: list[uuid.UUID]) -> list[Note]:
    """
    Fetch notes by a list of IDs.

    Args:
        ids: List of note IDs (UUIDs)

    Returns:
        List of Note dicts matching the given IDs.

    Notes for LLM Agent:
        - Returns an empty list if no notes match.
        - Useful for retrieving specific notes to show or update.
    """
    return db.get_note_by_ids(ids)


@mcp.tool
def get_notes() -> list[Note]:
    """
    Retrieve all notes in the database, most recent first.

    Returns:
        List of all note dicts.

    Notes for LLM Agent:
        - Use this to display all existing notes.
        - Returns an empty list if no notes exist.
    """
    return db.get_notes()


@mcp.tool
def delete_notes_by_ids(ids: list[uuid.UUID]) -> list[str]:
    """
    Delete notes by their IDs.

    Args:
        ids: List of note IDs to delete.

    Returns:
        List of deleted IDs.

    Notes for LLM Agent:
        - Use this to remove unwanted notes.
        - If an ID does not exist, it is ignored.
    """
    return db.delete_notes_by_ids(ids)


# Mount MCP HTTP app
mcp_app = mcp.http_app(path="/notes")
app = FastAPI(title="Notes", lifespan=mcp_app.lifespan)
app.mount("/mcp", mcp_app)

if __name__ == "__main__":
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)
