CREATE TABLE escalations (
    session TEXT PRIMARY KEY REFERENCES sessions(id),
    event TEXT NOT NULL REFERENCES events(id),
    due INTEGER NOT NULL
);
