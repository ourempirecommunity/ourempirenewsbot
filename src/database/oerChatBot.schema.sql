BEGIN TRANSACTION;

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    first_name TEXT NOT NULL,
    last_name TEXT DEFAULT NULL,
    username TEXT UNIQUE DEFAULT NULL
);

CREATE TABLE IF NOT EXISTS boosty_users (
    user_id PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    is_active INTEGER NOT NULL DEFAULT 1,
    date_register REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS restrictions (
    user_id PRIMARY KEY REFERENCES users(id) ON DELETE NO ACTION,
    admin_id INTEGER REFERENCES users(id) ON DELETE NO ACTION,
    reason TEXT,
    date_until REAL,
    date_register REAL NOT NULL
);

-- CREATE TABLE IF NOT EXISTS restrictions_log (
--     id TEXT PRIMARY KEY,
--     user_id INTEGER,
--     admin_id INTEGER REFERENCES users(id) ON DELETE NO ACTION,
--     reason TEXT,
--     date_until REAL,
--     date_register REAL NOT NULL
-- )

COMMIT;