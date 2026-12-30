-- +goose Up
CREATE TABLE users (
    id            BIGSERIAL PRIMARY KEY,
    email         TEXT        NOT NULL UNIQUE,
    password_hash TEXT        NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- booking owner; NULL for old bookings made before login existed
ALTER TABLE bookings ADD COLUMN user_id BIGINT REFERENCES users (id);

-- +goose Down
ALTER TABLE bookings DROP COLUMN user_id;
DROP TABLE users;
