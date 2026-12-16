"""
stats_manager.py – Compteur persistant de supports blanchis.
Stocké dans /var/lib/disk_eraser/stats.json.

Fiabilité en parallèle : plusieurs disques (et plusieurs lots) sont traités
simultanément dans des threads différents. Toute modification (lecture →
modification → écriture) est donc sérialisée :
  - par un verrou de threads (threading.RLock) dans le processus,
  - par un verrou de fichier (fcntl.flock) entre processus.
L'écriture reste atomique (fichier temporaire UNIQUE + fsync + os.replace).
"""
import fcntl
import json
import logging
import os
import tempfile
import threading
from contextlib import contextmanager
from datetime import datetime

STATS_DIR  = "/var/lib/disk_eraser"
STATS_FILE = os.path.join(STATS_DIR, "stats.json")
LOCK_FILE  = os.path.join(STATS_DIR, "stats.lock")

logger = logging.getLogger(__name__)

_thread_lock = threading.RLock()


@contextmanager
def _exclusive_lock():
    """Verrou exclusif (threads + processus) pour toute modification des stats."""
    with _thread_lock:
        os.makedirs(STATS_DIR, mode=0o700, exist_ok=True)
        fd = os.open(LOCK_FILE, os.O_CREAT | os.O_RDWR, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            yield
        finally:
            try:
                fcntl.flock(fd, fcntl.LOCK_UN)
            finally:
                os.close(fd)


def _default() -> dict:
    return {"wipe_count": 0, "wipe_history": []}


def _backup_corrupt_file() -> None:
    """Met de côté un fichier illisible pour qu'il ne soit jamais écrasé silencieusement."""
    try:
        backup = f"{STATS_FILE}.corrupt.{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        os.replace(STATS_FILE, backup)
        logger.error(f"Fichier de stats illisible conservé sous {backup}")
    except OSError as e:
        logger.error(f"Impossible de sauvegarder le fichier de stats corrompu : {e}")


def _load(backup_corrupt: bool = False) -> dict:
    """
    Charge le fichier stats ou retourne des valeurs par défaut.
    backup_corrupt=True (chemins d'écriture) : un fichier JSON corrompu est
    renommé avant d'être remplacé, afin de ne pas perdre l'historique.
    """
    if not os.path.isfile(STATS_FILE):
        return _default()
    try:
        with open(STATS_FILE, "r") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            raise json.JSONDecodeError("structure inattendue", "", 0)
        # Compat descendante
        if "wipe_count" not in data:
            data["wipe_count"] = 0
        if "wipe_history" not in data:
            data["wipe_history"] = []
        return data
    except json.JSONDecodeError as e:
        logger.error(f"Erreur lecture stats: {e}")
        if backup_corrupt:
            _backup_corrupt_file()
        return _default()
    except OSError as e:
        logger.error(f"Erreur lecture stats: {e}")
        return _default()


def _save(data: dict) -> bool:
    """Enregistre atomiquement les stats (fichier temporaire unique). Retourne True si OK."""
    os.makedirs(STATS_DIR, mode=0o700, exist_ok=True)
    tmp = None
    try:
        fd, tmp = tempfile.mkstemp(prefix="stats.", suffix=".tmp", dir=STATS_DIR)
        with os.fdopen(fd, "w") as f:
            json.dump(data, f, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, STATS_FILE)
        return True
    except OSError as e:
        logger.error(f"Erreur écriture stats: {e}")
        if tmp:
            try:
                os.remove(tmp)
            except OSError:
                pass
        return False


# ── API publique ───────────────────────────────────────────────────────────────

def get_wipe_count() -> int:
    """Retourne le nombre total de supports blanchis."""
    return _load().get("wipe_count", 0)


def get_history() -> list:
    """Retourne l'historique des blanchiments sous forme de liste de dicts."""
    return _load().get("wipe_history", [])


def record_wipe(disk_id: str, filesystem: str, method: str) -> int:
    """
    Enregistre un blanchiment réussi (thread-safe et process-safe).
    Retourne le nouveau compteur total.
    """
    with _exclusive_lock():
        data = _load(backup_corrupt=True)
        data["wipe_count"] = data.get("wipe_count", 0) + 1

        entry = {
            "date":       datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "disk_id":    disk_id,
            "filesystem": filesystem,
            "method":     method,
            "count_at":   data["wipe_count"],
        }
        data.setdefault("wipe_history", []).append(entry)

        _save(data)
        count = data["wipe_count"]
    logger.info(f"Support blanchi #{count} – {disk_id}")
    return count


def reset_counter() -> None:
    """Remet le compteur à zéro (réservé à l'interface admin)."""
    with _exclusive_lock():
        data = _load(backup_corrupt=True)
        data["wipe_count"]   = 0
        data["wipe_history"] = []
        _save(data)
    logger.info("Compteur de supports blanchis remis à zéro par l'administrateur.")