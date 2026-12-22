CREATE TABLE tasks (
    id         SERIAL PRIMARY KEY,
    title      TEXT        NOT NULL,
    priority   TEXT        NOT NULL DEFAULT 'medium' CHECK (priority IN ('low', 'medium', 'high')),
    due_date   DATE,
    done       BOOLEAN     NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
