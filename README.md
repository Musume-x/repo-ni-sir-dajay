# AIDRA Ticketing System (SQLite Auth)

## Run

```powershell
cd "C:\Users\k\Music\sirdajay"
python app.py
```

Then open `http://127.0.0.1:5000/`.

## Pages

- `/` Login
- `/register` Register
- `/home` Post-login welcome + “Book your tickets now” + button to landing page
- `/landing` Your existing landing page (`Pages/LandingPage/landing.html`)

## Database

- SQLite file: `data/app.db`
- Table: `users` (name, email unique, password_hash)

