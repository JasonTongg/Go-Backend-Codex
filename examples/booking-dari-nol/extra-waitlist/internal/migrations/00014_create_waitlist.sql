-- +goose Up
-- daftar tunggu event yang tiketnya habis; satu user hanya sekali per event
CREATE TABLE waitlist (
    id         BIGSERIAL PRIMARY KEY,
    event_id   BIGINT NOT NULL REFERENCES events (id),
    user_id    BIGINT NOT NULL REFERENCES users (id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (event_id, user_id)
);

-- +goose Down
DROP TABLE waitlist;
