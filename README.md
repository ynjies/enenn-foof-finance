# ENENN FOOF Excellence — Financial Management System
**Built by Baobab Consultancy**

## Quick setup (5 minutes)

### 1. Install Python (if not already installed)
Download from https://python.org — version 3.9 or higher.

### 2. Install dependencies
Open a terminal / command prompt in this folder and run:
```
pip install -r requirements.txt
```

### 3. Run the app
```
streamlit run app.py
```

The app will open automatically in your browser at http://localhost:8501

---

## Default login
- **Email:** admin@enenndoof.gm
- **Password:** admin123

> Change this immediately in Settings → Users after first login.

---

## What's included

| Module | Features |
|---|---|
| Dashboard | KPIs, program progress, income breakdown |
| Journal Entries | Double-entry bookkeeping, approval workflow |
| Payments | Salaries, suppliers, contractors — with approval |
| Programs | School construction, boreholes, solar, materials |
| Fund Sources | Grants, donations, self-funding tracking |
| Chart of Accounts | 29 pre-loaded NGO accounts |
| Asset Register | Buildings, equipment, solar, vehicles |
| Reports | Trial balance, I&E statement, program summary, audit log |
| Settings | User management, roles |

## User roles
| Role | What they can do |
|---|---|
| admin | Everything |
| finance_manager | Create, approve, post entries & payments |
| finance_officer | Create entries and payments |
| approver | Approve journal entries and payments |
| viewer | View only, no edits |

## Database
The app uses SQLite — a single file `enenn_foof.db` created automatically on first run.
No server or internet connection required. Back up this file regularly.

## Upgrading to the full system later
When ready to scale to a multi-tenant SaaS (PostgreSQL + cloud hosting),
contact Baobab Consultancy — the database schema is already designed and ready.

---
*ENENN FOOF Excellence Financial Management System v1.0*
*© 2026 Baobab Consultancy — The Gambia*
