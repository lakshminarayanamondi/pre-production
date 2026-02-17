# Subscription Management App

A simple Python app to manage user authentication and display role-based dashboards (admin and customer) using a CSV-backed data store.

## Overview
- `main.py`: Entry point. Orchestrates login and routes users to the correct dashboard.
- `auth.py`: Handles authentication (validates credentials, loads user records).
- `admin_dashboard.py`: Admin-specific actions (e.g., view/manage subscriptions/users).
- `customer_dashboard.py`: Customer-specific actions (e.g., view personal subscription status).
- `data/subscription_data.csv`: CSV data store for users/subscriptions.

## Requirements
- Python 3.9+

No external packages required unless your local changes add them.

## How to Run
```bash
python main.py
```

On Windows PowerShell (from the project folder):
```powershell
python .\main.py
```

## Data Format
`data/subscription_data.csv` should contain rows similar to:
- Required columns (typical): `user_id,username,password_hash_or_plain,role,plan,status,renewal_date`
- Roles: `admin` or `customer`

Example (illustrative only):
```csv
user_id,username,password,role,plan,status,renewal_date
1,alice,alice123,admin,pro,active,2025-12-31
2,bob,bob123,customer,basic,active,2025-11-15
```
Your actual schema may vary—adjust the file headers and the parsing logic in `auth.py`/dashboards accordingly.

## Typical Flow
1. Run `main.py`.
2. Enter username/password.
3. If credentials are valid, the app detects the role and opens:
   - Admin: `admin_dashboard` features
   - Customer: `customer_dashboard` features

## Common Edits
- Add new user fields: update CSV headers and the code that reads/parses records.
- Change roles/permissions: adjust checks where role is evaluated in `main.py` and dashboards.
- Update authentication: modify `auth.py` to hash/verify passwords securely.

## Troubleshooting
- File not found: ensure `data/subscription_data.csv` exists and has correct headers.
- Login fails: verify username/password in CSV and the parsing logic in `auth.py`.
- Encoding errors: save CSV as UTF-8.

## Future Improvements
- Use password hashing (e.g., `bcrypt`).
- Replace CSV with SQLite/PostgreSQL.
- Add tests and logging.
- Add CLI flags or a minimal GUI.

---
This README is a quick reference “comment file” to make the project easy to understand.

- running 
 -streamlit run main.py
 -before going to run the code you have install the all dependencies and requirements 
 