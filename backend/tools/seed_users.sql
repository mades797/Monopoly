-- "user" is a reserved word in SQL, so it's quoted below to be safe.

INSERT INTO "user" (username, email, hashed_password, is_active, created_at)
VALUES
    ('alice',   'alice@example.com',   'REPLACE_WITH_REAL_HASH', 1, CURRENT_TIMESTAMP),
    ('bob',     'bob@example.com',     'REPLACE_WITH_REAL_HASH', 1, CURRENT_TIMESTAMP),
    ('carol',   'carol@example.com',   'REPLACE_WITH_REAL_HASH', 1, CURRENT_TIMESTAMP),
    ('dave',    'dave@example.com',    'REPLACE_WITH_REAL_HASH', 1, CURRENT_TIMESTAMP),
    ('erin',    'erin@example.com',    'REPLACE_WITH_REAL_HASH', 1, CURRENT_TIMESTAMP),
    ('frank',   'frank@example.com',   'REPLACE_WITH_REAL_HASH', 0, CURRENT_TIMESTAMP);