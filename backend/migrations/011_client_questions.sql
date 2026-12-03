CREATE TABLE client_questions (
    batch TEXT PRIMARY KEY, tenant TEXT NOT NULL, host TEXT NOT NULL,
    client TEXT NOT NULL, at INTEGER NOT NULL, questions INTEGER NOT NULL
);
CREATE INDEX client_questions_window ON client_questions(tenant,host,client,at);
