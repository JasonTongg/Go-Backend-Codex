-- +goose Up
CREATE TABLE events (
    id        BIGSERIAL PRIMARY KEY,
    name      TEXT        NOT NULL,
    starts_at TIMESTAMPTZ NOT NULL,
    price     BIGINT      NOT NULL,
    quota     INTEGER     NOT NULL
);

-- +goose Down
DROP TABLE events;
