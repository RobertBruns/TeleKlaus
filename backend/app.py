import hmac
import json
import os
import sqlite3
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Annotated, Literal
from uuid import UUID, uuid4

from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

from clients import read_clients, token_digest

app = FastAPI(title="Claude Remote", version="1.0")
prefix = "/api/v1"
tenant = os.getenv("REMOTE_TENANT", "personal")
actor = os.getenv("REMOTE_USER", "owner")
host = os.getenv("REMOTE_HOST", "development")


@contextmanager
def db():
    connection = sqlite3.connect(os.environ["REMOTE_DB"], timeout=10, isolation_level=None)
    connection.row_factory = sqlite3.Row
    try:
        connection.execute("PRAGMA foreign_keys=ON")
        connection.execute("BEGIN IMMEDIATE")
        yield connection
        connection.commit()
    except BaseException:
        connection.rollback()
        raise
    finally:
        connection.close()


@app.on_event("startup")
def migrate():
    credentials = [os.environ[k] for k in ("REMOTE_AGENT_TOKEN", "REMOTE_USER_TOKEN")]
    if any(len(key) < 32 or not key.isascii() for key in credentials) or credentials[0] == credentials[1]:
        raise RuntimeError("Configure two distinct random ASCII tokens of at least 32 characters")
    with db() as connection:
        revision = connection.execute("PRAGMA user_version").fetchone()[0]
        steps = sorted(Path(__file__).with_name("migrations").glob("[0-9][0-9][0-9]_*.sql"))
        if revision > len(steps):
            raise RuntimeError(f"Unsupported database revision {revision}")
        for number, path in enumerate(steps[revision:], start=revision + 1):
            for statement in path.read_text().split(";"):
                if statement.strip():
                    connection.execute(statement)
            connection.execute(f"PRAGMA user_version={number}")


agent_bearer = HTTPBearer(auto_error=False, scheme_name="AgentToken")
user_bearer = HTTPBearer(auto_error=False, scheme_name="UserToken")


def authorize(credentials, variable):
    presented = credentials.credentials if credentials else ""
    if not hmac.compare_digest(presented.encode(), os.environ[variable].encode()):
        raise HTTPException(401, "Invalid credentials", {"WWW-Authenticate": "Bearer"})


def agent_access(credentials):
    presented = credentials.credentials if credentials else ""
    if hmac.compare_digest(presented.encode(), os.environ["REMOTE_AGENT_TOKEN"].encode()):
        return None, ()
    filename = os.getenv("REMOTE_CLIENTS_FILE")
    if presented and filename:
        try:
            clients = read_clients(Path(filename))
        except (OSError, ValueError):
            clients = {}
        digest = token_digest(presented)
        for name, entry in clients.items():
            if hmac.compare_digest(digest, entry["sha256"]):
                return name, entry["scopes"]
    raise HTTPException(401, "Invalid credentials", {"WWW-Authenticate": "Bearer"})


def agent(credentials: HTTPAuthorizationCredentials | None = Depends(agent_bearer)):
    client, _ = agent_access(credentials)
    if client is not None:
        raise HTTPException(403, "Full agent access required")


def agent_scope(scope):
    def scoped(credentials: HTTPAuthorizationCredentials | None = Depends(agent_bearer)):
        client, scopes = agent_access(credentials)
        if client is not None and scope not in scopes:
            raise HTTPException(403, "Client scope required")
        return client

    return Depends(scoped)


def user(credentials: HTTPAuthorizationCredentials | None = Depends(user_bearer)):
    authorize(credentials, "REMOTE_USER_TOKEN")


Agent = Depends(agent)
User = Depends(user)
AskClient = agent_scope("ask")
JobsClient = agent_scope("jobs")
Mode = Literal["interactive", "autonomous"]


class SessionInput(BaseModel):
    id: UUID
    project: str = Field(min_length=1, max_length=160)
    mode: Mode = "interactive"


class ModeInput(BaseModel):
    mode: Mode


class QuestionInput(BaseModel):
    id: UUID
    prompt: str = Field(min_length=1, max_length=2000)


class BatchInput(BaseModel):
    id: UUID
    summary: str = Field(min_length=1, max_length=2000)
    questions: list[QuestionInput] = Field(min_length=1, max_length=20)


class Answer(BaseModel):
    question_id: UUID
    action: Literal["answer", "approve", "decline"]
    text: str = Field(default="", max_length=4000)


class DecisionInput(BaseModel):
    id: UUID
    answers: list[Answer] = Field(min_length=1, max_length=20)


class DeviceInput(BaseModel):
    token: str = Field(pattern=r"^[a-f0-9]{32,512}$")
    kind: Literal["alert", "voip"] = "alert"
    environment: Literal["sandbox", "production"] | None = None


class StatusInput(BaseModel):
    id: UUID
    kind: Literal["progress", "complete", "error", "attention", "resumed"]
    detail: str = Field(default="", max_length=500)


def owned_session(connection, session, client=None):
    row = connection.execute(
        "SELECT * FROM sessions WHERE id=? AND tenant=? AND host=? AND (? IS NULL OR client=?)",
        (str(session), tenant, host, client, client),
    ).fetchone()
    if row is None:
        raise HTTPException(404, "Session not found")
    return row


def batch_row(connection, batch):
    row = connection.execute(
        """SELECT b.*, d.state AS decision_state FROM batches b
           JOIN sessions s ON s.id=b.session LEFT JOIN decisions d ON d.batch=b.id
           WHERE b.id=? AND s.tenant=? AND s.host=?""",
        (str(batch), tenant, host),
    ).fetchone()
    if row is None:
        raise HTTPException(404, "Batch not found")
    return row


def public_batch(row):
    return {"id": row["id"], "session": row["session"], "state": row["decision_state"] or "open",
            **json.loads(row["content"])}


def event(connection, session, kind, subject, event_id=None, detail=None):
    identifier = str(event_id or uuid4())
    previous = connection.execute("SELECT session,kind,subject FROM events WHERE id=?", (identifier,)).fetchone()
    identity = (str(session), kind, str(subject))
    if previous:
        if tuple(previous) != identity:
            raise HTTPException(409, "Event identity conflict")
        return identifier
    connection.execute("INSERT INTO events(id,session,kind,subject,detail,at) VALUES(?,?,?,?,?,?)",
                       (identifier, *identity, detail, int(time.time())))
    alert, call = {"question", "complete", "error", "attention"}, {"question"}
    if kind in alert:
        connection.execute(
            """INSERT INTO push_queue SELECT ?,token FROM devices
               WHERE tenant=? AND actor=? AND (kind='alert' OR ?)""",
            (identifier, tenant, actor, kind in call),
        )
    if kind == "attention":
        connection.execute(
            """INSERT INTO escalations(session,event,due) SELECT id,?,? FROM sessions WHERE id=? AND closed=0
               ON CONFLICT(session) DO UPDATE SET event=excluded.event,due=excluded.due""",
            (identifier, int(time.time()) + int(os.getenv("REMOTE_ESCALATE_SECONDS", "600")), str(session)),
        )
    elif kind == "resumed":
        clear_escalation(connection, session)
    return identifier


def clear_escalation(connection, session):
    connection.execute("DELETE FROM escalations WHERE session=?", (str(session),))
    connection.execute("""DELETE FROM push_queue WHERE event IN
        (SELECT id FROM events WHERE session=? AND kind='attention')
        AND token IN (SELECT token FROM devices WHERE kind='voip')""", (str(session),))


@app.get(prefix + "/health")
def health():
    with db() as connection:
        connection.execute("SELECT 1")
    return {"ok": True}


@app.post(prefix + "/agent/sessions/upsert")
def upsert(data: SessionInput, client: str | None = AskClient):
    if client is not None and data.mode != "autonomous":
        raise HTTPException(403, "Ask clients require autonomous mode")
    with db() as connection:
        connection.execute(
            """INSERT INTO sessions(id,tenant,host,project,mode,client) VALUES(?,?,?,?,?,?)
               ON CONFLICT(id) DO NOTHING""",
            (str(data.id), tenant, host, data.project, data.mode, client),
        )
        previous = owned_session(connection, data.id, client)
        if previous["project"] != data.project:
            raise HTTPException(409, "Session project conflict")
        connection.execute("UPDATE sessions SET seen=unixepoch() WHERE id=?", (str(data.id),))
        return dict(owned_session(connection, data.id, client))


def close_session(session, client=None):
    with db() as connection:
        owned_session(connection, session, client)
        connection.execute("UPDATE sessions SET closed=1 WHERE id=?", (str(session),))
        clear_escalation(connection, session)
        return {"closed": True}


@app.post(prefix + "/sessions/{session}/close", dependencies=[User])
def close(session: UUID):
    return close_session(session)


@app.post(prefix + "/agent/sessions/{session}/close")
def close_agent_session(session: UUID, client: str | None = AskClient):
    return close_session(session, client)


def admit_questions(connection, client, batch, count):
    if client is None:
        return
    try:
        policy = read_clients(Path(os.environ["REMOTE_CLIENTS_FILE"]))[client]
    except (OSError, ValueError, KeyError):
        raise HTTPException(401, "Client access changed")
    now = int(time.time())
    quiet = policy.get("quiet_hours_utc")
    if quiet:
        hour = datetime.fromtimestamp(now, timezone.utc).hour
        start, end = quiet
        blocked = start <= hour < end if start < end else hour >= start or hour < end
        if blocked:
            retry = ((end - hour) % 24) * 3600 - now % 3600
            raise HTTPException(429, "Client quiet hours (UTC)", {"Retry-After": str(retry)})
    usage = connection.execute(
        """SELECT at,questions FROM client_questions
           WHERE tenant=? AND host=? AND client=? AND at>? ORDER BY at""",
        (tenant, host, client, now - 3600),
    ).fetchall()
    if sum(row["questions"] for row in usage) + count > policy.get("questions_per_hour", 20):
        retry = max(1, usage[0]["at"] + 3600 - now) if usage else 3600
        raise HTTPException(429, "Client question limit reached", {"Retry-After": str(retry)})
    connection.execute("DELETE FROM client_questions WHERE at<=?", (now - 3600,))
    connection.execute("INSERT INTO client_questions VALUES(?,?,?,?,?,?)",
                       (str(batch), tenant, host, client, now, count))


@app.post(prefix + "/agent/sessions/{session}/batches")
def create_batch(session: UUID, data: BatchInput, client: str | None = AskClient):
    document = data.model_dump_json(exclude={"id"})
    if len({q.id for q in data.questions}) != len(data.questions):
        raise HTTPException(422, "Question IDs must be unique")
    with db() as connection:
        owner = owned_session(connection, session, client)
        existing = connection.execute("SELECT session,content FROM batches WHERE id=?", (str(data.id),)).fetchone()
        if existing is not None:
            if tuple(existing) != (str(session), document):
                raise HTTPException(409, "Batch identity conflict")
        else:
            if client is not None and owner["closed"]:
                raise HTTPException(409, "Session closed")
            if owner["mode"] != "autonomous":
                raise HTTPException(409, "Session requires autonomous opt-in")
            admit_questions(connection, client, data.id, len(data.questions))
            connection.execute("INSERT INTO batches VALUES(?,?,?)", (str(data.id), str(session), document))
            event(connection, session, "question", data.id)
        return public_batch(batch_row(connection, data.id))


@app.post(prefix + "/agent/sessions/{session}/events", dependencies=[Agent])
def status(session: UUID, data: StatusInput):
    with db() as connection:
        owned_session(connection, session)
        return {"id": event(connection, session, data.kind, session, data.id, data.detail or None)}


@app.get(prefix + "/agent/sessions/{session}/decisions")
def decisions(session: UUID, client: str | None = AskClient):
    with db() as connection:
        owned_session(connection, session, client)
        rows = connection.execute(
            """SELECT d.id,d.batch,d.content FROM decisions d JOIN batches b ON b.id=d.batch
               WHERE b.session=? AND d.state='pending' ORDER BY d.rowid""", (str(session),)
        ).fetchall()
        return [{"id": row["id"], "batch": row["batch"], "answers": json.loads(row["content"])} for row in rows]


@app.post(prefix + "/agent/sessions/{session}/decisions/{decision}/ack")
def acknowledge(session: UUID, decision: UUID, client: str | None = AskClient):
    with db() as connection:
        owned_session(connection, session, client)
        row = connection.execute(
            """SELECT d.state FROM decisions d JOIN batches b ON b.id=d.batch
               WHERE d.id=? AND b.session=?""", (str(decision), str(session))
        ).fetchone()
        if row is None:
            raise HTTPException(404, "Decision not found")
        if row["state"] == "pending":
            connection.execute("UPDATE decisions SET state='acknowledged' WHERE id=?", (str(decision),))
            event(connection, session, "acknowledged", decision)
        return {"state": "acknowledged"}


@app.get(prefix + "/sessions", dependencies=[User])
def sessions(all: bool = False):
    with db() as connection:
        return [dict(row) for row in connection.execute(
            """SELECT id,project,mode,seen,client FROM sessions WHERE tenant=? AND host=? AND (closed=0 OR ?)
               ORDER BY seen DESC,id""", (tenant, host, all)
        )]


@app.get(prefix + "/sessions/{session}", dependencies=[User])
def session_detail(session: UUID):
    with db() as connection:
        row = owned_session(connection, session)
        return {key: row[key] for key in ("id", "project", "mode", "seen", "client")}


@app.patch(prefix + "/sessions/{session}/mode", dependencies=[User])
def mode(session: UUID, data: ModeInput):
    with db() as connection:
        owned_session(connection, session)
        connection.execute("UPDATE sessions SET mode=? WHERE id=?", (data.mode, str(session)))
    return data


@app.get(prefix + "/question-batches", dependencies=[User])
def batches():
    with db() as connection:
        rows = connection.execute(
            """SELECT b.*,d.state AS decision_state FROM batches b JOIN sessions s ON s.id=b.session
               LEFT JOIN decisions d ON d.batch=b.id WHERE s.tenant=? AND s.host=?
               AND (s.closed=0 OR d.state IS NOT NULL) ORDER BY b.rowid DESC""",
            (tenant, host),
        )
        return [public_batch(row) for row in rows]


@app.get(prefix + "/question-batches/{batch}", dependencies=[User])
def batch_detail(batch: UUID):
    with db() as connection:
        return public_batch(batch_row(connection, batch))


@app.post(prefix + "/question-batches/{batch}/answers", dependencies=[User])
def answer(batch: UUID, data: DecisionInput):
    serialized = json.dumps([item.model_dump(mode="json") for item in data.answers], sort_keys=True)
    with db() as connection:
        row = batch_row(connection, batch)
        required = {q["id"] for q in json.loads(row["content"])["questions"]}
        supplied = {str(item.question_id) for item in data.answers}
        if supplied != required or len(data.answers) != len(required):
            raise HTTPException(422, "Answer each question exactly once")
        if any(a.action == "answer" and not a.text.strip() for a in data.answers):
            raise HTTPException(422, "Text answers require content")
        previous = connection.execute("SELECT id,batch,content,state FROM decisions WHERE id=? OR batch=?",
                                      (str(data.id), str(batch))).fetchall()
        if previous:
            if len(previous) == 1 and tuple(previous[0])[:3] == (str(data.id), str(batch), serialized):
                return {"id": str(data.id), "state": previous[0]["state"]}
            raise HTTPException(409, "Decision identity conflict")
        connection.execute("INSERT INTO decisions(id,batch,actor,content) VALUES(?,?,?,?)",
                           (str(data.id), str(batch), actor, serialized))
        event(connection, row["session"], "decision", data.id)
        return {"id": str(data.id), "state": "pending"}


@app.get(prefix + "/events", dependencies=[User])
def events(cursor: int = 0):
    with db() as connection:
        rows = connection.execute(
            """SELECT e.* FROM events e JOIN sessions s ON s.id=e.session
               WHERE s.tenant=? AND s.host=? AND e.seq>? ORDER BY e.seq LIMIT 100""",
            (tenant, host, cursor),
        )
        return [dict(row) for row in rows]


@app.post(prefix + "/devices/register", dependencies=[User])
def register(data: DeviceInput):
    with db() as connection:
        connection.execute("INSERT OR IGNORE INTO devices(token,tenant,actor,kind) VALUES(?,?,?,?)",
                           (data.token, tenant, actor, data.kind))
        if connection.execute("SELECT tenant,actor FROM devices WHERE token=?", (data.token,)).fetchone()[:] != (tenant, actor):
            raise HTTPException(409, "Device ownership conflict")
        if data.environment:
            connection.execute("UPDATE devices SET environment=? WHERE token=?", (data.environment, data.token))
    return {"registered": True}


@app.get(prefix + "/events/{event_id}", dependencies=[User])
def event_detail(event_id: UUID):
    with db() as connection:
        row = connection.execute(
            """SELECT e.* FROM events e JOIN sessions s ON s.id=e.session
               WHERE s.tenant=? AND s.host=? AND e.id=?""", (tenant, host, str(event_id))
        ).fetchone()
        if row is None:
            raise HTTPException(404, "Event not found")
        return dict(row)


ProjectName = Annotated[str, Field(min_length=1, max_length=160, pattern=r"^[A-Za-z0-9._-]+$")]
JobProfile = Literal["lesen", "bearbeiten"]


class JobInput(BaseModel):
    id: UUID
    project: ProjectName
    prompt: str = Field(min_length=1, max_length=4000)
    profile: JobProfile


class AgentJobInput(JobInput):
    source: Literal["cli", "cron"] = "cli"


class JobStateInput(BaseModel):
    state: Literal["running", "done", "failed"]
    session: UUID | None = None
    summary: str | None = Field(default=None, max_length=2000)


class ProjectsInput(BaseModel):
    names: list[ProjectName]


def owned_job(connection, identifier):
    row = connection.execute("SELECT * FROM jobs WHERE id=? AND tenant=? AND host=?",
                             (str(identifier), tenant, host)).fetchone()
    if row is None:
        raise HTTPException(404, "Job not found")
    return dict(row)


def add_job(data, source, client=None):
    identity = (tenant, host, data.project, data.prompt, data.profile, source, client)
    with db() as connection:
        previous = connection.execute("SELECT tenant,host,project,prompt,profile,source,client FROM jobs WHERE id=?",
                                      (str(data.id),)).fetchone()
        if previous:
            if tuple(previous) != identity:
                raise HTTPException(409, "Job identity conflict")
        else:
            project = connection.execute("SELECT 1 FROM projects WHERE name=? AND tenant=? AND host=?",
                                         (data.project, tenant, host)).fetchone()
            if project is None:
                raise HTTPException(404, "Project not found")
            connection.execute("INSERT INTO jobs(id,tenant,host,project,prompt,profile,source,client) VALUES(?,?,?,?,?,?,?,?)",
                               (str(data.id), *identity))
        return owned_job(connection, data.id)


@app.post(prefix + "/jobs", dependencies=[User])
def create_job(data: JobInput):
    return add_job(data, "app")


@app.post(prefix + "/agent/jobs")
def create_agent_job(data: AgentJobInput, client: str | None = JobsClient):
    if client is not None and data.source != "cli":
        raise HTTPException(403, "Scoped clients may only submit CLI jobs")
    return add_job(data, data.source, client)


def list_jobs(client=None):
    with db() as connection:
        return [dict(row) for row in connection.execute(
            """SELECT * FROM jobs WHERE tenant=? AND host=? AND (? IS NULL OR client=?)
               ORDER BY created DESC,rowid DESC LIMIT 50""", (tenant, host, client, client)
        )]


@app.get(prefix + "/jobs", dependencies=[User])
def jobs():
    return list_jobs()


@app.get(prefix + "/agent/jobs")
def agent_jobs(client: str | None = JobsClient):
    return list_jobs(client)


@app.post(prefix + "/jobs/{identifier}/cancel", dependencies=[User])
def cancel_job(identifier: UUID):
    with db() as connection:
        job = owned_job(connection, identifier)
        if job["state"] == "cancelled":
            return job
        if job["state"] != "queued":
            raise HTTPException(409, "Only queued jobs can be cancelled")
        connection.execute("UPDATE jobs SET state='cancelled',updated=unixepoch() WHERE id=?", (str(identifier),))
        return owned_job(connection, identifier)


@app.post(prefix + "/agent/jobs/claim", dependencies=[Agent], responses={204: {"description": "No queued job"}})
def claim_job():
    with db() as connection:
        row = connection.execute(
            "SELECT id FROM jobs WHERE tenant=? AND host=? AND state='queued' ORDER BY created,rowid LIMIT 1",
            (tenant, host),
        ).fetchone()
        if row is None:
            return Response(status_code=204)
        connection.execute("UPDATE jobs SET state='running',updated=unixepoch() WHERE id=?", (row["id"],))
        return owned_job(connection, row["id"])


@app.post(prefix + "/agent/jobs/interrupt", dependencies=[Agent])
def interrupt_jobs():
    """The runner calls this on start: a job still `running` then belongs to a runner that died."""
    with db() as connection:
        cursor = connection.execute(
            "UPDATE jobs SET state='interrupted',summary=?,updated=unixepoch() WHERE tenant=? AND host=? AND state='running'",
            ("Unterbrochen – bitte prüfen", tenant, host),
        )
        return {"count": cursor.rowcount}


@app.post(prefix + "/agent/jobs/{identifier}/state", dependencies=[Agent])
def update_job(identifier: UUID, data: JobStateInput):
    with db() as connection:
        job = owned_job(connection, identifier)
        session = str(data.session) if data.session else job["session"]
        summary = data.summary if data.summary is not None else job["summary"]
        target = (data.state, session, summary)
        if job["session"] and job["session"] != session:
            raise HTTPException(409, "Job session conflict")
        if target == (job["state"], job["session"], job["summary"]):
            return job
        if job["state"] != "running":
            raise HTTPException(409, "Only running jobs can change state")
        connection.execute("UPDATE jobs SET state=?,session=?,summary=?,updated=unixepoch() WHERE id=?",
                           (*target, str(identifier)))
        return owned_job(connection, identifier)


@app.get(prefix + "/projects", dependencies=[User])
@app.get(prefix + "/agent/projects", dependencies=[JobsClient])
def projects():
    with db() as connection:
        return [row["name"] for row in connection.execute(
            "SELECT name FROM projects WHERE tenant=? AND host=? ORDER BY name COLLATE NOCASE,name", (tenant, host))]


@app.post(prefix + "/agent/projects", dependencies=[Agent])
def publish_projects(data: ProjectsInput):
    names = set(data.names)
    if names.intersection({".", ".."}):
        raise HTTPException(422, "Invalid project name")
    with db() as connection:
        connection.execute("DELETE FROM projects WHERE tenant=? AND host=?", (tenant, host))
        connection.executemany("INSERT INTO projects VALUES(?,?,?,unixepoch())",
                               ((name, tenant, host) for name in names))
    return {"count": len(names)}
