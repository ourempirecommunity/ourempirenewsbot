BEGIN TRANSACTION;

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    first_name TEXT NOT NULL,
    last_name TEXT DEFAULT NULL,
    username TEXT UNIQUE DEFAULT NULL
);

CREATE TABLE IF NOT EXISTS chats (
    id INTEGER PRIMARY KEY,
    "type" TEXT NOT NULL,
    title TEXT DEFAULT NULL,
    username TEXT DEFAULT NULL,
    first_name TEXT DEFAULT NULL,
    last_name TEXT DEFAULT NULL,
    is_forum INTEGER NOT NULL DEFAULT 0 CHECK (is_forum >= 0 AND is_forum <= 1) -- BOOLEAN
);

CREATE TABLE IF NOT EXISTS boosty_users (
    user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active >= 0 AND is_active <= 1), -- BOOLEAN
    date_register REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS fan_chats (
    chat_id INTEGER PRIMARY KEY REFERENCES chats(id) ON DELETE CASCADE,
    code_name TEXT NOT NULL UNIQUE,
    emoji TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS restrictions (
    id TEXT PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    admin_id INTEGER REFERENCES users(id),
    "type" TEXT NOT NULL CHECK ("type" in ('appeal', 'ban', 'mute', 'kick', 'crm')), -- Запрет подавать апелляции, бан/мут/кик в сетке, запрет играть в ЦРМ
    reason TEXT NOT NULL,
    reason_forgive TEXT DEFAULT NULL,
    is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active >= 0 AND is_active <= 1), -- BOOLEAN
    date_until REAL,
    date_register REAL NOT NULL
);

COMMIT;