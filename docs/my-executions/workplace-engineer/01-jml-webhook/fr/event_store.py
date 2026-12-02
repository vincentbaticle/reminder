"""Persistent record of HRIS events, shared by every worker and kept across restarts."""

import sqlite3
from datetime import datetime, timedelta

STALE_CLAIM = timedelta(minutes=10)


# Bien : une table avec une clé unique sur event_id, pas un ensemble en mémoire
class SqliteEventStore:
    """Track each event as in_progress then done, in SQLite (a real job would use its database)."""

    def __init__(self, path: str = ":memory:") -> None:
        self.db = sqlite3.connect(path, isolation_level=None)
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS hris_events ("
            " event_id TEXT PRIMARY KEY,"
            " status TEXT NOT NULL CHECK (status IN ('in_progress', 'done')),"
            " claimed_at TEXT NOT NULL)"
        )

    # Bien : la clé unique tranche entre deux workers qui reçoivent le même événement
    def claim(self, event_id: str, now: datetime) -> str:
        """Reserve an event; return claimed, done (already applied) or busy (another worker has it)."""
        try:
            self.db.execute(
                "INSERT INTO hris_events VALUES (?, 'in_progress', ?)", (event_id, now.isoformat())
            )
            return "claimed"
        except sqlite3.IntegrityError:
            status, claimed_at = self.db.execute(
                "SELECT status, claimed_at FROM hris_events WHERE event_id = ?", (event_id,)
            ).fetchone()
        if status == "done":
            return "done"
        if now - datetime.fromisoformat(claimed_at) < STALE_CLAIM:
            return "busy"
        taken = self.db.execute(
            "UPDATE hris_events SET claimed_at = ? WHERE event_id = ? AND status = 'in_progress'"
            " AND claimed_at = ?",
            (now.isoformat(), event_id, claimed_at),
        ).rowcount
        return "claimed" if taken == 1 else "busy"

    # Exemple : l'événement est marqué appliqué seulement quand toutes ses actions ont réussi
    def mark_done(self, event_id: str) -> None:
        """Record that every action of the event succeeded."""
        self.db.execute("UPDATE hris_events SET status = 'done' WHERE event_id = ?", (event_id,))

    # Exemple : un échec ou un report libère l'événement pour le prochain envoi du SIRH
    def release(self, event_id: str) -> None:
        """Forget an unfinished claim so the next delivery can retry it."""
        self.db.execute(
            "DELETE FROM hris_events WHERE event_id = ? AND status = 'in_progress'", (event_id,)
        )

    # Exemple : lecture de l'état, utile aux tests et au tableau de bord
    def status(self, event_id: str) -> str | None:
        """Return in_progress, done, or None for an unknown event."""
        row = self.db.execute(
            "SELECT status FROM hris_events WHERE event_id = ?", (event_id,)
        ).fetchone()
        return row[0] if row else None
