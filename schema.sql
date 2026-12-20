CREATE TABLE IF NOT EXISTS admins (
 id INTEGER PRIMARY KEY, login TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS services (
 id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, cents INTEGER NOT NULL CHECK(cents>0)
);
CREATE TABLE IF NOT EXISTS appointments (
 id INTEGER PRIMARY KEY, day TEXT NOT NULL, hour INTEGER NOT NULL CHECK(hour BETWEEN 9 AND 17),
 service_id INTEGER NOT NULL REFERENCES services(id), phone TEXT NOT NULL,
 name TEXT NOT NULL DEFAULT '', car TEXT NOT NULL DEFAULT '', note TEXT NOT NULL DEFAULT '',
 status TEXT NOT NULL DEFAULT 'confirmed' CHECK(status IN ('confirmed','completed','cancelled','no_show'))
);
CREATE UNIQUE INDEX IF NOT EXISTS one_booking ON appointments(day,hour) WHERE status!='cancelled';
CREATE TABLE IF NOT EXISTS blocked_slots (
 day TEXT NOT NULL, hour INTEGER NOT NULL CHECK(hour BETWEEN 9 AND 17), PRIMARY KEY(day,hour)
);
CREATE TABLE IF NOT EXISTS products (
 id INTEGER PRIMARY KEY, kind TEXT NOT NULL CHECK(kind IN ('riepas','diski')),
 brand TEXT NOT NULL, model TEXT NOT NULL, diameter INTEGER NOT NULL,
 cents INTEGER NOT NULL CHECK(cents>0), stock INTEGER NOT NULL CHECK(stock>=0),
 visible INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS tires (
 product_id INTEGER PRIMARY KEY REFERENCES products(id), width INTEGER NOT NULL,
 profile INTEGER NOT NULL, season TEXT NOT NULL, load_index INTEGER NOT NULL, speed TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS rims (
 product_id INTEGER PRIMARY KEY REFERENCES products(id), rim_width REAL NOT NULL,
 pcd TEXT NOT NULL, et INTEGER NOT NULL, dia REAL NOT NULL, material TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS vehicles (
 id INTEGER PRIMARY KEY, brand TEXT NOT NULL, model TEXT NOT NULL, year INTEGER NOT NULL, variant TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS vehicle_sizes (
 id INTEGER PRIMARY KEY, vehicle_id INTEGER NOT NULL REFERENCES vehicles(id),
 width INTEGER, profile INTEGER, diameter INTEGER, rim_width REAL, pcd TEXT, et INTEGER, dia REAL
);
CREATE TABLE IF NOT EXISTS reservations (
 id INTEGER PRIMARY KEY, phone TEXT NOT NULL, created INTEGER NOT NULL, expires INTEGER NOT NULL,
 status TEXT NOT NULL CHECK(status IN ('reserved','sold','cancelled')),
 appointment_id INTEGER UNIQUE REFERENCES appointments(id)
);
CREATE TABLE IF NOT EXISTS reservation_items (
 reservation_id INTEGER NOT NULL REFERENCES reservations(id), product_id INTEGER NOT NULL REFERENCES products(id),
 qty INTEGER NOT NULL CHECK(qty>0), cents INTEGER NOT NULL CHECK(cents>0), PRIMARY KEY(reservation_id,product_id)
);
CREATE INDEX IF NOT EXISTS item_product ON reservation_items(product_id);
