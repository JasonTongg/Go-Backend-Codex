-- +goose Up
CREATE TABLE products (
    id    BIGSERIAL PRIMARY KEY,
    name  VARCHAR(100) NOT NULL,
    price BIGINT NOT NULL CHECK (price > 0)
);

-- +goose Down
DROP TABLE products;
