import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'enenn_foof.db')

def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    conn = get_conn()
    c = conn.cursor()

    c.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id        INTEGER PRIMARY KEY AUTOINCREMENT,
        name      TEXT NOT NULL,
        email     TEXT NOT NULL UNIQUE,
        password  TEXT NOT NULL,
        role      TEXT NOT NULL DEFAULT 'staff'
                        CHECK(role IN ('admin','finance_manager','finance_officer','approver','viewer'))
    );

    CREATE TABLE IF NOT EXISTS accounts (
        id        INTEGER PRIMARY KEY AUTOINCREMENT,
        code      TEXT NOT NULL UNIQUE,
        name      TEXT NOT NULL,
        type      TEXT NOT NULL CHECK(type IN ('asset','liability','equity','revenue','expense')),
        category  TEXT
    );

    CREATE TABLE IF NOT EXISTS fund_sources (
        id            INTEGER PRIMARY KEY AUTOINCREMENT,
        name          TEXT NOT NULL,
        type          TEXT NOT NULL CHECK(type IN ('grant','donation','self_funding','other')),
        donor_name    TEXT,
        total_amount  REAL DEFAULT 0,
        start_date    TEXT,
        end_date      TEXT,
        status        TEXT DEFAULT 'active'
    );

    CREATE TABLE IF NOT EXISTS programs (
        id            INTEGER PRIMARY KEY AUTOINCREMENT,
        name          TEXT NOT NULL,
        type          TEXT,
        description   TEXT,
        status        TEXT DEFAULT 'active'
                          CHECK(status IN ('planned','active','completed','suspended')),
        budget        REAL DEFAULT 0,
        spent         REAL DEFAULT 0,
        start_date    TEXT,
        end_date      TEXT,
        location      TEXT,
        beneficiaries INTEGER DEFAULT 0
    );

    CREATE TABLE IF NOT EXISTS journal_entries (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        reference   TEXT NOT NULL UNIQUE,
        entry_date  TEXT NOT NULL,
        description TEXT,
        status      TEXT DEFAULT 'draft'
                        CHECK(status IN ('draft','pending_approval','approved','posted')),
        created_by  INTEGER REFERENCES users(id),
        approved_by INTEGER REFERENCES users(id),
        created_at  TEXT DEFAULT (datetime('now'))
    );

    CREATE TABLE IF NOT EXISTS journal_lines (
        id               INTEGER PRIMARY KEY AUTOINCREMENT,
        journal_entry_id INTEGER NOT NULL REFERENCES journal_entries(id) ON DELETE CASCADE,
        account_id       INTEGER NOT NULL REFERENCES accounts(id),
        fund_source_id   INTEGER REFERENCES fund_sources(id),
        program_id       INTEGER REFERENCES programs(id),
        debit            REAL DEFAULT 0,
        credit           REAL DEFAULT 0,
        narration        TEXT
    );

    CREATE TABLE IF NOT EXISTS payments (
        id              INTEGER PRIMARY KEY AUTOINCREMENT,
        payment_type    TEXT NOT NULL,
        payee_name      TEXT NOT NULL,
        amount          REAL NOT NULL,
        method          TEXT DEFAULT 'bank_transfer',
        status          TEXT DEFAULT 'pending'
                            CHECK(status IN ('pending','approved','paid','rejected')),
        payment_date    TEXT,
        fund_source_id  INTEGER REFERENCES fund_sources(id),
        program_id      INTEGER REFERENCES programs(id),
        created_by      INTEGER REFERENCES users(id),
        approved_by     INTEGER REFERENCES users(id),
        notes           TEXT,
        created_at      TEXT DEFAULT (datetime('now'))
    );

    CREATE TABLE IF NOT EXISTS budgets (
        id             INTEGER PRIMARY KEY AUTOINCREMENT,
        account_id     INTEGER NOT NULL REFERENCES accounts(id),
        program_id     INTEGER REFERENCES programs(id),
        fund_source_id INTEGER REFERENCES fund_sources(id),
        fiscal_year    INTEGER NOT NULL,
        amount         REAL NOT NULL,
        spent          REAL DEFAULT 0
    );

    CREATE TABLE IF NOT EXISTS assets (
        id               INTEGER PRIMARY KEY AUTOINCREMENT,
        name             TEXT NOT NULL,
        category         TEXT,
        program_id       INTEGER REFERENCES programs(id),
        purchase_value   REAL,
        current_value    REAL,
        purchase_date    TEXT,
        location         TEXT,
        status           TEXT DEFAULT 'active'
    );

    CREATE TABLE IF NOT EXISTS audit_logs (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id    INTEGER REFERENCES users(id),
        action     TEXT NOT NULL,
        table_name TEXT NOT NULL,
        record_id  INTEGER,
        notes      TEXT,
        created_at TEXT DEFAULT (datetime('now'))
    );
    """)

    # Seed admin user (password: admin123)
    c.execute("SELECT COUNT(*) FROM users")
    if c.fetchone()[0] == 0:
        c.execute("""INSERT INTO users (name,email,password,role)
                     VALUES ('System Admin','admin@enenndoof.gm','admin123','admin')""")

    # Seed Chart of Accounts
    c.execute("SELECT COUNT(*) FROM accounts")
    if c.fetchone()[0] == 0:
        accounts = [
            ('1001','Cash at hand','asset','Current Assets'),
            ('1002','Cash at bank','asset','Current Assets'),
            ('1003','Mobile money wallet','asset','Current Assets'),
            ('1010','Accounts receivable','asset','Current Assets'),
            ('1020','Prepayments','asset','Current Assets'),
            ('1100','Buildings','asset','Fixed Assets'),
            ('1101','Equipment & tools','asset','Fixed Assets'),
            ('1102','Solar installations','asset','Fixed Assets'),
            ('1103','Vehicles','asset','Fixed Assets'),
            ('2001','Accounts payable','liability','Current Liabilities'),
            ('2002','Accrued expenses','liability','Current Liabilities'),
            ('3001','Unrestricted funds','equity','Net Assets'),
            ('3002','Restricted grant funds','equity','Net Assets'),
            ('3003','Retained surplus','equity','Net Assets'),
            ('4001','Grant income','revenue','Income'),
            ('4002','Donation income','revenue','Income'),
            ('4003','Self-generated income','revenue','Income'),
            ('5001','Staff salaries','expense','Staff Costs'),
            ('5002','Staff allowances','expense','Staff Costs'),
            ('5010','Office rent','expense','Operational'),
            ('5011','Utilities','expense','Operational'),
            ('5012','Office supplies','expense','Operational'),
            ('5020','Construction materials','expense','Program Costs'),
            ('5021','Contractor payments','expense','Program Costs'),
            ('5022','Borehole drilling costs','expense','Program Costs'),
            ('5023','Solar equipment costs','expense','Program Costs'),
            ('5024','School materials supply','expense','Program Costs'),
            ('5030','Depreciation','expense','Non-cash'),
            ('5040','Audit & professional fees','expense','Admin'),
        ]
        c.executemany("INSERT INTO accounts (code,name,type,category) VALUES (?,?,?,?)", accounts)

    # Seed Fund Sources
    c.execute("SELECT COUNT(*) FROM fund_sources")
    if c.fetchone()[0] == 0:
        sources = [
            ('UNICEF School Grant 2026','grant','UNICEF',500000,'2026-01-01','2026-12-31','active'),
            ('Community Donations Fund','donation','General Public',120000,'2026-01-01',None,'active'),
            ('Self-Funding Reserve','self_funding',None,80000,'2026-01-01',None,'active'),
        ]
        c.executemany("""INSERT INTO fund_sources
            (name,type,donor_name,total_amount,start_date,end_date,status) VALUES (?,?,?,?,?,?,?)""", sources)

    # Seed Programs
    c.execute("SELECT COUNT(*) FROM programs")
    if c.fetchone()[0] == 0:
        programs = [
            ('School Construction — Brikama','School construction','Building of 3 classrooms','active',250000,170000,'2026-01-15','2026-09-30','Brikama, WCR',400),
            ('Borehole Drilling — 5 Communities','Borehole drilling','Clean water access','active',180000,162000,'2026-02-01','2026-07-31','West Coast Region',2500),
            ('Solar Lighting — 12 Villages','Solar lighting','Off-grid solar panels','active',160000,72000,'2026-03-01','2026-11-30','NBR & CRR',1200),
            ('School Materials Supply','Materials supply','Books, desks, chalkboards','active',80000,35000,'2026-01-01','2026-12-31','Nationwide',800),
        ]
        c.executemany("""INSERT INTO programs
            (name,type,description,status,budget,spent,start_date,end_date,location,beneficiaries)
            VALUES (?,?,?,?,?,?,?,?,?,?)""", programs)

    conn.commit()
    conn.close()

def log_action(user_id, action, table_name, record_id=None, notes=None):
    conn = get_conn()
    conn.execute("""INSERT INTO audit_logs (user_id,action,table_name,record_id,notes)
                    VALUES (?,?,?,?,?)""", (user_id, action, table_name, record_id, notes))
    conn.commit()
    conn.close()
