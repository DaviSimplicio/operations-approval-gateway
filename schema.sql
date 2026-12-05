PRAGMA foreign_keys=ON;
CREATE TABLE customers (id TEXT PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE orders (
    id TEXT PRIMARY KEY, customer TEXT NOT NULL REFERENCES customers, status TEXT NOT NULL, version INTEGER NOT NULL
);
CREATE TABLE grants (
    actor TEXT NOT NULL, customer TEXT NOT NULL REFERENCES customers, permission TEXT NOT NULL,
    PRIMARY KEY (actor,customer,permission)
);
CREATE TABLE proposals (
    id INTEGER PRIMARY KEY, actor TEXT NOT NULL, target TEXT NOT NULL REFERENCES orders, tool TEXT NOT NULL,
    reason TEXT NOT NULL, revision INTEGER NOT NULL, order_version INTEGER NOT NULL, fingerprint TEXT NOT NULL,
    state TEXT NOT NULL, reviewer TEXT, expires INTEGER
);
CREATE TABLE tasks (proposal INTEGER PRIMARY KEY REFERENCES proposals, target TEXT NOT NULL, reason TEXT NOT NULL);
CREATE TABLE audit (id INTEGER PRIMARY KEY, proposal INTEGER NOT NULL REFERENCES proposals,
                    actor TEXT NOT NULL, action TEXT NOT NULL, at INTEGER NOT NULL);
