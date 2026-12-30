-- +goose Up
-- penjaga terakhir: apa pun kodenya, sold tidak boleh minus atau melebihi quota
ALTER TABLE events
    ADD CONSTRAINT events_sold_check CHECK (sold >= 0 AND sold <= quota);

-- +goose Down
ALTER TABLE events DROP CONSTRAINT events_sold_check;
