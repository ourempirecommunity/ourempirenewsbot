BEGIN TRANSACTION;

CREATE TABLE IF NOT EXISTS boosty_users (
    "user_id" INTEGER PRIMARY KEY, -- UID подписчика + уникальный идентефикатор
    "is_active" BOOLEAN NOT NULL DEFAULT TRUE CHECK(is_active IN (0, 1)), -- Активна ли подписка?
    "register_date" REAL NOT NULL -- Дата, когда бот заметил подписчика
);

CREATE TABLE IF NOT EXISTS restrictions (
    "id" TEXT PRIMARY KEY, -- Уникальный идентефикатор наказания
    "user_id" INTEGER NOT NULL, -- UID того, кто был наказан
    "admin_id" INTEGER NOT NULL, -- UID администратора, выдавшего наказание
    "type" TEXT NOT NULL CHECK ("type" in ('APPEAL', 'BAN', 'MUTE', 'KICK', 'CRM', 'ALL')), -- Запрет подавать апелляции, бан/мут/кик в сетке, запрет играть в ЦРМ
    "reason" TEXT NOT NULL, -- Причина наказания
    "reason_forgive" TEXT DEFAULT NULL,  -- Причина снятия наказания
    "is_active" BOOLEAN NOT NULL DEFAULT TRUE CHECK(is_active IN (0, 1)), -- Активно ли наказание?
    "until_date" REAL, -- До какой даты будет длиться наказание
    "register_date" REAL NOT NULL -- Дата выдачи наказания
);

CREATE TABLE IF NOT EXISTS appeals (
    "id" TEXT PRIMARY KEY, -- Уникальный идентефикатор апелляции
    "user_id" INTEGER NOT NULL, -- UID пользлвателя, который подал апелляцию
    "admin_id" INTEGER DEFAULT NULL, -- UID администратора, разбиравшего(ющий) апелляцию
    "status" TEXT NOT NULL DEFAULT 'SENDED' CHECK ("status" in ('SENDED', 'TAKEN', 'DENIED', 'TIMEOUTED', 'FORGIVED', 'REJECTED')), -- Статус: отправлена, разбирается, отклонено без разбора, выдан таймаут, провещение, отказ
    "messages_qty" INTEGER NOT NULL DEFAULT 0, -- Количество сообщений
    "user_private_message_url" TEXT NOT NULL, -- Ссылка на сообщение в админ чате об апелляции
    "admin_chat_message_url" TEXT NOT NULL, -- Ссылка на сообщение в админ чате об апелляции
    "timeout_restriction_id" TEXT DEFAULT NULL REFERENCES restrictions(id) ON DELETE SET NULL, -- Если выдан таймаут, то ID наказания
    "register_date" REAL NOT NULL -- Дата создания апелляции
);

CREATE TABLE IF NOT EXISTS appeals_messages (
    "id" INTEGER PRIMARY KEY AUTOINCREMENT, -- Уникальный идентефикатор сообщения внутри апелляции
    "appeal_id" TEXT NOT NULL REFERENCES appeals(id) ON DELETE CASCADE, -- ID связанной апеляции
    "message_id" INTEGER NOT NULL, -- ID сообщения по счёту внутри апелляции
    "sender" TEXT NOT NULL CHECK ("sender" in ('USER', 'ADMIN', 'BOT')), -- Отправитель: апеллянт, админ, бот
    "text" TEXT NOT NULL, -- Текст сообщения
    "emoji_reaction" TEXT DEFAULT NULL, -- Реакция, поставленная на сообщение
    "is_removed" INTEGER NOT NULL DEFAULT 0, -- Было ли сообщение удалено?
    "register_date" REAL NOT NULL -- Дата отправки сообщения внутри апелляции
);

CREATE INDEX IF NOT EXISTS idx_appeals_messages_appeal_id ON appeals_messages ("appeal_id");
CREATE INDEX IF NOT EXISTS idx_appeals_messages_appeal_message ON appeals_messages ("appeal_id", "message_id");

COMMIT;