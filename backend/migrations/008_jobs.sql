CREATE TABLE projects (
    name TEXT NOT NULL,
    tenant TEXT NOT NULL,
    host TEXT NOT NULL,
    seen INTEGER NOT NULL,
    PRIMARY KEY(tenant,host,name)
);
CREATE TABLE jobs (
    id TEXT PRIMARY KEY,
    tenant TEXT NOT NULL,
    host TEXT NOT NULL,
    project TEXT NOT NULL,
    prompt TEXT NOT NULL,
    profile TEXT NOT NULL CHECK(profile IN ('lesen','bearbeiten')),
    source TEXT NOT NULL CHECK(source IN ('app','cli','cron')),
    state TEXT NOT NULL DEFAULT 'queued' CHECK(state IN ('queued','running','done','failed','cancelled')),
    session TEXT,
    summary TEXT,
    created INTEGER NOT NULL DEFAULT (unixepoch()),
    updated INTEGER NOT NULL DEFAULT (unixepoch())
);
CREATE INDEX jobs_scope_state ON jobs(tenant,host,state,created);
