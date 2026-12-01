CREATE TABLE jobs_new (
    id TEXT PRIMARY KEY,
    tenant TEXT NOT NULL,
    host TEXT NOT NULL,
    project TEXT NOT NULL,
    prompt TEXT NOT NULL,
    profile TEXT NOT NULL CHECK(profile IN ('lesen','bearbeiten')),
    source TEXT NOT NULL CHECK(source IN ('app','cli','cron')),
    state TEXT NOT NULL DEFAULT 'queued' CHECK(state IN ('queued','running','done','failed','cancelled','interrupted')),
    session TEXT,
    summary TEXT,
    created INTEGER NOT NULL DEFAULT (unixepoch()),
    updated INTEGER NOT NULL DEFAULT (unixepoch()),
    client TEXT
);
INSERT INTO jobs_new (id,tenant,host,project,prompt,profile,source,state,session,summary,created,updated,client)
    SELECT id,tenant,host,project,prompt,profile,source,state,session,summary,created,updated,client FROM jobs;
DROP TABLE jobs;
ALTER TABLE jobs_new RENAME TO jobs;
CREATE INDEX jobs_scope_state ON jobs(tenant,host,state,created)
