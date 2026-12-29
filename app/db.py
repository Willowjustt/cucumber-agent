import json
import sqlite3
import threading
import time
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "app.db"
DISEASES_JSON = ROOT / "data" / "diseases.json"

_lock = threading.Lock()
_conn: sqlite3.Connection | None = None


def _seg(text: str) -> str:
    import jieba
    return " ".join(jieba.lcut(text))


def get_conn() -> sqlite3.Connection:
    global _conn
    if _conn is None:
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        _conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
        _conn.row_factory = sqlite3.Row
    return _conn


def init_db() -> None:
    with _lock:
        c = get_conn()
        c.executescript(
            """
            CREATE TABLE IF NOT EXISTS sessions(
              id TEXT PRIMARY KEY,
              created_at TEXT
            );
            CREATE TABLE IF NOT EXISTS messages(
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              session_id TEXT,
              role TEXT,
              content TEXT,
              image_id TEXT,
              created_at TEXT
            );
            CREATE TABLE IF NOT EXISTS tool_calls(
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              session_id TEXT,
              round INTEGER,
              tool TEXT,
              args TEXT,
              result TEXT,
              success INTEGER,
              duration_ms INTEGER,
              created_at TEXT
            );
            CREATE TABLE IF NOT EXISTS llm_usage(
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              session_id TEXT,
              round INTEGER,
              prompt_tokens INTEGER,
              completion_tokens INTEGER,
              total_tokens INTEGER,
              created_at TEXT
            );
            CREATE TABLE IF NOT EXISTS diseases(
              id INTEGER PRIMARY KEY,
              name_en TEXT,
              name_cn TEXT,
              symptoms TEXT,
              cause TEXT,
              treatment TEXT,
              prevention TEXT,
              diagnostic_points TEXT,
              source_title TEXT,
              source_org TEXT,
              source_url TEXT,
              source_date TEXT,
              excerpt TEXT,
              verified_at TEXT
            );
            CREATE TABLE IF NOT EXISTS feedbacks(
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              session_id TEXT,
              image_id TEXT,
              predicted_label TEXT,
              predicted_label_cn TEXT,
              confidence REAL,
              reason TEXT,
              status TEXT DEFAULT '待人工复核',
              created_at TEXT
            );
            """
        )
        try:
            c.execute(
                "CREATE VIRTUAL TABLE diseases_fts USING fts5("
                "name_cn, symptoms, cause, treatment, prevention, diagnostic_points)"
            )
        except sqlite3.OperationalError:
            pass
        c.commit()
        for col in ["source_title", "source_org", "source_url", "source_date", "excerpt", "verified_at"]:
            try:
                c.execute(f"ALTER TABLE diseases ADD COLUMN {col} TEXT")
            except sqlite3.OperationalError:
                pass
        c.commit()
    import_diseases()


def import_diseases() -> None:
    data = json.loads(DISEASES_JSON.read_text(encoding="utf-8"))
    with _lock:
        c = get_conn()
        c.execute("DELETE FROM diseases")
        c.execute("DELETE FROM diseases_fts")
        for i, d in enumerate(data["diseases"], 1):
            c.execute(
                "INSERT INTO diseases(id,name_en,name_cn,symptoms,cause,treatment,prevention,diagnostic_points,source_title,source_org,source_url,source_date,excerpt,verified_at)"
                " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (i, d["name_en"], d["name_cn"], d["symptoms"], d["cause"],
                 d["treatment"], d["prevention"], d["diagnostic_points"],
                 d.get("source_title", ""), d.get("source_org", "来源待核实"),
                 d.get("source_url", ""), d.get("source_date", ""),
                 d.get("excerpt", ""), d.get("verified_at", "")),
            )
            c.execute(
                "INSERT INTO diseases_fts(rowid,name_cn,symptoms,cause,treatment,prevention,diagnostic_points)"
                " VALUES (?,?,?,?,?,?,?)",
                (i, _seg(d["name_cn"]), _seg(d["symptoms"]), _seg(d["cause"]),
                 _seg(d["treatment"]), _seg(d["prevention"]), _seg(d["diagnostic_points"])),
            )
        c.commit()


def create_session() -> str:
    sid = uuid.uuid4().hex
    with _lock:
        c = get_conn()
        c.execute("INSERT INTO sessions(id,created_at) VALUES (?,?)", (sid, _now()))
        c.commit()
    return sid


def add_message(session_id: str, role: str, content: str, image_id: str | None = None) -> None:
    with _lock:
        c = get_conn()
        c.execute(
            "INSERT INTO messages(session_id,role,content,image_id,created_at) VALUES (?,?,?,?,?)",
            (session_id, role, content, image_id, _now()),
        )
        c.commit()


def get_messages(session_id: str) -> list[dict]:
    with _lock:
        c = get_conn()
        rows = c.execute(
            "SELECT role,content FROM messages WHERE session_id=? ORDER BY id", (session_id,)
        ).fetchall()
    return [{"role": r["role"], "content": r["content"]} for r in rows]


def get_messages_with_meta(session_id: str) -> list[dict]:
    with _lock:
        c = get_conn()
        rows = c.execute(
            "SELECT role,content,image_id FROM messages WHERE session_id=? ORDER BY id", (session_id,)
        ).fetchall()
    return [{"role": r["role"], "content": r["content"], "image_id": r["image_id"]} for r in rows]


def add_tool_call(session_id, round_, tool, args, result, success, duration_ms) -> None:
    with _lock:
        c = get_conn()
        c.execute(
            "INSERT INTO tool_calls(session_id,round,tool,args,result,success,duration_ms,created_at)"
            " VALUES (?,?,?,?,?,?,?,?)",
            (session_id, round_, tool, args, result, int(success), duration_ms, _now()),
        )
        c.commit()


def add_usage(session_id, round_, prompt, completion, total) -> None:
    with _lock:
        c = get_conn()
        c.execute(
            "INSERT INTO llm_usage(session_id,round,prompt_tokens,completion_tokens,total_tokens,created_at)"
            " VALUES (?,?,?,?,?,?)",
            (session_id, round_, prompt, completion, total, _now()),
        )
        c.commit()


def search_diseases_fts(match_expr: str, top_n: int = 3) -> list[dict]:
    with _lock:
        c = get_conn()
        rows = c.execute(
            "SELECT rowid, rank FROM diseases_fts WHERE diseases_fts MATCH ? ORDER BY rank LIMIT ?",
            (match_expr, top_n),
        ).fetchall()
        results = []
        for r in rows:
            d = c.execute("SELECT * FROM diseases WHERE id=?", (r["rowid"],)).fetchone()
            if d:
                results.append(dict(d))
    return results


def get_disease_by_name_cn(name_cn: str) -> dict | None:
    with _lock:
        c = get_conn()
        r = c.execute("SELECT * FROM diseases WHERE name_cn=?", (name_cn,)).fetchone()
    return dict(r) if r else None


def get_session_records(session_id: str) -> dict:
    with _lock:
        c = get_conn()
        sess = c.execute("SELECT * FROM sessions WHERE id=?", (session_id,)).fetchone()
        msgs = c.execute("SELECT * FROM messages WHERE session_id=? ORDER BY id", (session_id,)).fetchall()
        tcs = c.execute("SELECT * FROM tool_calls WHERE session_id=? ORDER BY id", (session_id,)).fetchall()
        usg = c.execute("SELECT * FROM llm_usage WHERE session_id=? ORDER BY id", (session_id,)).fetchall()
        fbs = c.execute("SELECT * FROM feedbacks WHERE session_id=? ORDER BY id", (session_id,)).fetchall()
    return {
        "session": dict(sess) if sess else None,
        "messages": [dict(m) for m in msgs],
        "tool_calls": [dict(t) for t in tcs],
        "usage": [dict(u) for u in usg],
        "feedbacks": [dict(f) for f in fbs],
    }


def add_feedback(session_id, image_id, predicted_label, predicted_label_cn, confidence, reason) -> int:
    with _lock:
        c = get_conn()
        cur = c.execute(
            "INSERT INTO feedbacks(session_id,image_id,predicted_label,predicted_label_cn,confidence,reason,status,created_at)"
            " VALUES (?,?,?,?,?,?,?,?)",
            (session_id, image_id, predicted_label, predicted_label_cn, confidence, reason, "待人工复核", _now()),
        )
        c.commit()
        return cur.lastrowid


def get_feedbacks(session_id: str) -> list[dict]:
    with _lock:
        c = get_conn()
        rows = c.execute(
            "SELECT * FROM feedbacks WHERE session_id=? ORDER BY id", (session_id,)
        ).fetchall()
    return [dict(r) for r in rows]


def _now() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")