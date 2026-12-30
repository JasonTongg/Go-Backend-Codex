-- +goose Up
-- satu baris = satu kursi yang sudah dipesan
CREATE TABLE seats (
    id         BIGSERIAL PRIMARY KEY,
    event_id   BIGINT  NOT NULL REFERENCES events (id),
    seat_no    INTEGER NOT NULL,
    booking_id BIGINT  NOT NULL REFERENCES bookings (id) ON DELETE CASCADE,
    -- satu kursi di satu event hanya boleh muncul sekali
    CONSTRAINT seats_event_id_seat_no_key UNIQUE (event_id, seat_no)
);

-- +goose Down
DROP TABLE seats;
