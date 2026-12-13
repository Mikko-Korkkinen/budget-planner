CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT UNIQUE,
    password_hash TEXT
);

CREATE TABLE bplan (
    id INTEGER PRIMARY KEY,
    title TEXT,
    owner_id INTEGER REFERENCES users,
    budget INTEGER,
    classification TEXT,
    access_code TEXT UNIQUE
);

CREATE TABLE expenses (
    id INTEGER PRIMARY KEY,
    bplan_id INTEGER REFERENCES bplan,
    expense_title TEXT,
    expense_amount INTEGER
);

CREATE TABLE accesses (
    id INTEGER PRIMARY KEY,
    user_id INTEGER REFERENCES users,
    access_code TEXT REFERENCES bplan(access_code)
);

CREATE TABLE comments (
    id INTEGER PRIMARY KEY,
    bplan_id INTEGER REFERENCES bplan,
    user_id INTEGER REFERENCES users,
    comment TEXT,
    created_at TEXT DEFAULT (datetime('now', 'localtime'))
);

CREATE INDEX idx_bplan_owner_title ON bplan(owner_id, title);
CREATE INDEX idx_expenses_plan ON expenses(bplan_id);
CREATE UNIQUE INDEX idx_accesses_user_code ON accesses(user_id, access_code);
CREATE INDEX idx_accesses_code ON accesses(access_code);
CREATE INDEX idx_comments_plan ON comments(bplan_id);
