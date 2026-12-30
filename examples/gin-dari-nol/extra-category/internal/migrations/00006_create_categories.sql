-- +goose Up
CREATE TABLE categories (
    id   BIGSERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE
);

-- +goose Down
DROP TABLE categories;
