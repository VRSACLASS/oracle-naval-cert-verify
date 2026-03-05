import sqlite3
from flask import g


def get_db(app=None):
    if 'db' not in g:
        from flask import current_app
        db_path = (app or current_app).config['DATABASE']
        g.db = sqlite3.connect(db_path)
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()


def init_db(app):
    app.teardown_appcontext(close_db)
    with app.app_context():
        db = get_db(app)
        db.execute('''
            CREATE TABLE IF NOT EXISTS certificates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                certificate_number TEXT UNIQUE NOT NULL,
                vessel_name TEXT NOT NULL,
                imo_number TEXT NOT NULL,
                issue_date TEXT NOT NULL,
                expiry_date TEXT NOT NULL DEFAULT '',
                serial_no TEXT NOT NULL DEFAULT '',
                status TEXT NOT NULL DEFAULT 'Valid',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        db.commit()

        columns = [row[1] for row in db.execute('PRAGMA table_info(certificates)').fetchall()]
        if 'expiry_date' not in columns:
            db.execute("ALTER TABLE certificates ADD COLUMN expiry_date TEXT NOT NULL DEFAULT ''")
            db.commit()
        if 'serial_no' not in columns:
            db.execute("ALTER TABLE certificates ADD COLUMN serial_no TEXT NOT NULL DEFAULT ''")
            db.commit()

        cursor = db.execute('SELECT COUNT(*) FROM certificates')
        if cursor.fetchone()[0] == 0:
            sample_data = [
                ('CERT-2024-001', 'MV Ocean Star', 'IMO 9876543', '2024-01-15', '2025-01-15', 'Valid'),
                ('CERT-2024-002', 'SS Pacific Voyager', 'IMO 1234567', '2024-03-20', '2025-03-20', 'Valid'),
                ('CERT-2024-003', 'MV Atlantic Runner', 'IMO 5678901', '2024-06-10', '2025-06-10', 'Expired'),
                ('CERT-2024-004', 'SS Northern Light', 'IMO 2345678', '2024-09-05', '2025-09-05', 'Valid'),
                ('CERT-2024-005', 'MV Southern Cross', 'IMO 3456789', '2024-11-22', '2025-11-22', 'Revoked'),
            ]
            db.executemany(
                'INSERT INTO certificates (certificate_number, vessel_name, imo_number, issue_date, expiry_date, status) VALUES (?, ?, ?, ?, ?, ?)',
                sample_data
            )
            db.commit()
