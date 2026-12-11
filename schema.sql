
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS recipients (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    account_number TEXT NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(id)
);

CREATE TABLE IF NOT EXISTS transfers (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    recipient_id INTEGER NOT NULL,
    amount NUMERIC NOT NULL CHECK (amount >= 10 AND amount <= 1000),
    fee NUMERIC NOT NULL CHECK (fee >= 2),
    total NUMERIC NOT NULL,
    status TEXT NOT NULL CHECK (
        status IN ('PENDING', 'PAID', 'FAILED', 'CANCELLED')
    ),
    created_at TEXT NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(id),
    FOREIGN KEY (recipient_id) REFERENCES recipients(id)
);

INSERT OR IGNORE INTO customers (id, name, email) VALUES
(1, 'Tariro Moyo', 'tariro@example.com'),
(2, 'Brian Ndlovu', 'brian@example.com'),
(3, 'Rudo Chikomo', 'rudo@example.com');

INSERT OR IGNORE INTO recipients (id, customer_id, name, account_number) VALUES
(1, 1, 'Grace Moyo', 'ACC1001'),
(2, 1, 'Peter Moyo', 'ACC1002'),
(3, 2, 'Mary Ndlovu', 'ACC2001'),
(4, 2, 'John Ndlovu', 'ACC2002'),
(5, 3, 'Tendai Chikomo', 'ACC3001');

INSERT OR IGNORE INTO transfers
(id, customer_id, recipient_id, amount, fee, total, status, created_at)
VALUES
(1, 1, 1, 50, 2, 52, 'PENDING', '2026-12-10T08:00:00+00:00'),
(2, 1, 2, 100, 3, 103, 'PAID', '2026-12-10T09:00:00+00:00'),
(3, 2, 3, 200, 6, 206, 'FAILED', '2026-12-09T10:00:00+00:00'),
(4, 2, 4, 10, 2, 12, 'CANCELLED', '2026-12-09T11:00:00+00:00'),
(5, 3, 5, 500, 15, 515, 'PAID', '2026-12-08T12:00:00+00:00'),
(6, 1, 1, 75, 2.25, 77.25, 'PENDING', '2026-12-11T07:00:00+00:00'),
(7, 2, 3, 1000, 30, 1030, 'PAID', '2026-12-11T08:00:00+00:00'),
(8, 3, 5, 25, 2, 27, 'FAILED', '2026-12-07T14:00:00+00:00'),
(9, 1, 2, 300, 9, 309, 'CANCELLED', '2026-12-06T15:00:00+00:00'),
(10, 2, 4, 66.67, 2, 68.67, 'PENDING', '2026-12-11T06:00:00+00:00');
