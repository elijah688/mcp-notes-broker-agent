import psycopg2
import psycopg2.pool
import psycopg2.extras
from src.model.model import Note
import uuid
from psycopg2.extras import execute_values

psycopg2.extras.register_uuid()


def dedupe_notes_by_id(notes: list[Note]) -> list[Note]:
    """
    Given a list of Note objects, return a new list where each id appears only once.
    If the same id appears multiple times, keep the last occurrence.
    """
    note_map = {}
    for note in notes:
        note_map[note.id] = note  # last occurrence wins
    return list(note_map.values())


class Database:
    def __init__(self, dsn: str, minconn: int = 1, maxconn: int = 5):
        self._pool = psycopg2.pool.SimpleConnectionPool(minconn, maxconn, dsn)

    def upsert_notes(self, notes: list[Note]) -> list[Note]:
        """
        Upserts a list of Note objects.
        Returns the inserted or updated Note objects with final DB values.
        """
        if not notes:
            return []

        notes = dedupe_notes_by_id(notes)

        query = """
            INSERT INTO notes (id, title, content, created_at, updated_at)
            VALUES %s
            ON CONFLICT (id) DO UPDATE SET
                title = EXCLUDED.title,
                content = EXCLUDED.content,
                updated_at = NOW()
            RETURNING id, title, content, created_at, updated_at
        """

        values = [
            (
                str(note.id),
                note.title,
                note.content,
                note.created_at,
                note.updated_at,
            )
            for note in notes
        ]

        conn = self._pool.getconn()
        try:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                psycopg2.extras.execute_values(cur, query, values)
                rows = cur.fetchall()
                conn.commit()
                return [Note(**row) for row in rows]
        finally:
            self._pool.putconn(conn)

    def delete_notes_by_ids(self, ids: list[uuid.UUID]) -> list[str]:
        if not ids:
            return []

        query = "DELETE FROM notes WHERE id = ANY(%s) RETURNING id"

        conn = self._pool.getconn()
        try:
            with conn.cursor() as cur:
                # Ensure we pass actual UUID objects, not strings
                cur.execute(query, (ids,))
                deleted_rows = cur.fetchall()
                conn.commit()  # important
                return [str(row[0]) for row in deleted_rows]
        finally:
            self._pool.putconn(conn)

    def get_note_by_ids(self, ids: list[uuid.UUID]) -> list[Note]:
        """
        Fetch notes by a list of IDs.
        Returns a list of Note objects. Returns [] if no matches found.
        """
        if not ids:
            return []

        query = """
            SELECT id, title, content, created_at, updated_at
            FROM notes
            WHERE id = ANY(%s)
        """

        conn = self._pool.getconn()
        try:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(query, (ids,))
                rows = cur.fetchall()
                return [Note(**row) for row in rows]
        finally:
            self._pool.putconn(conn)

    def get_notes(self) -> list[Note]:
        query = """
            SELECT id, title, content, created_at, updated_at
            FROM notes
            ORDER BY updated_at DESC;
            """
        conn = self._pool.getconn()
        try:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(query)
                rows = cur.fetchall()
                return [Note(**row) for row in rows]
        finally:
            self._pool.putconn(conn)
