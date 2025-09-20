import os
import uuid
from datetime import datetime, timezone
from dotenv import load_dotenv

from src.db.db import (
    Database,
    Note,
)


load_dotenv()

DSN = os.getenv("POSTGRES_DSN", "")


def main():
    db = Database(dsn=DSN)

    now = datetime.now(timezone.utc)

    # --- 1. Create multiple notes ---
    notes_to_insert = [
        Note(
            id=uuid.UUID("3ed445ca-16e2-47a8-b4e3-b8312fc84e7c"),
            title="Example Note 1",
            content="This is test note 1.",
            created_at=now,
            updated_at=now,
        ),
        Note(
            id=uuid.UUID("1f3d2813-ff07-4f5e-bf69-d01d8c691b20"),
            title="Example Note 2",
            content="This is test note 2.",
            created_at=now,
            updated_at=now,
        ),
        # Duplicate ID to test deduplication/upsert
        Note(
            id=uuid.UUID("1db32dde-6086-4781-bc11-306c20fa2a82"),
            title="Example Note 3",
            content="This is test note 3.",
            created_at=now,
            updated_at=now,
        ),
    ]

    # Create
    db.upsert_notes(notes_to_insert)
    print("Inserted notes:")
    for n in notes_to_insert:
        print(f"  {n.id} - {n.title}")

    # Get All
    all_notes = db.get_notes()
    print("\nAll notes in DB:")
    for n in all_notes:
        print(f"  {n.id} - {n.title} - {n.content}")

    # Upsert
    for n in notes_to_insert:
        n.title = "x"
    db.upsert_notes(notes_to_insert)
    print("Inserted notes:")
    for n in notes_to_insert:
        print(f"  {n.id} - {n.title}")

    # Get By IDs
    fetched_notes = db.get_note_by_ids(
        [n.id for n in notes_to_insert if n.id is not None][:1]
    )
    print("\nFetched notes by IDs:")
    for n in fetched_notes:
        print(f"  {n.id} - {n.title} - {n.content}")

    # --- 4. Delete notes by IDs ---
    # Delete By IDs
    delete_ids = [
        n.id for i, n in enumerate(notes_to_insert) if i == 1 and n.id is not None
    ]
    deleted = db.delete_notes_by_ids(delete_ids)
    print(f"\nDeleted note IDs: {deleted}")


if __name__ == "__main__":
    main()
