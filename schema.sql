BEGIN TRANSACTION;

CREATE TABLE IF NOT EXISTS boosty_users (
    user_id INTEGER PRIMARY KEY,    -- UID подписчика
    is_active BOOLEAN NOT NULL DEFAULT TRUE CHECK(is_active IN (0, 1)), -- Активна ли подписка?
    register_date REAL NOT NULL -- Дата, когда бот заметил подписчика
);

CREATE TABLE IF NOT EXISTS restrictions (
    id TEXT PRIMARY KEY,    -- Уникальный идентефикатор наказания
    user_id INTEGER NOT NULL,   -- UID того, кто был наказан
    admin_id INTEGER NOT NULL,  -- UID администратора, выдавшего наказание
    "type" TEXT NOT NULL CHECK ("type" in ('APPEAL', 'BAN', 'MUTE', 'KICK', 'CRM', 'ALL')), -- Запрет подавать апелляции, бан/мут/кик в сетке, запрет играть в ЦРМ
    reason TEXT NOT NULL,   -- Причина наказания
    reason_forgive TEXT DEFAULT NULL,   -- Причина снятия наказание
    is_active BOOLEAN NOT NULL DEFAULT TRUE CHECK(is_active IN (0, 1)), -- Активно ли наказание?
    until_date REAL,    -- До какой даты будет длиться наказание
    register_date REAL NOT NULL  -- Дата выдачи наказания
);

COMMIT;