# Resume Project

This repository contains a simple full‑stack resume builder application.

## Project structure
```
resume-project/
├─ backend/                # FastAPI backend
│   └─ app/
│        └─ services/      # Service layer (e.g., extractor)
├─ frontend/               # React frontend (Vite)
│   └─ src/
├─ .venv/                  # Python virtual environment (auto‑generated)
├─ run.bat                 # Starts the backend and frontend
├─ stop.bat                # Stops the running processes
├─ requirements.txt        # Python dependencies
└─ README.md               # This file
```

## Prerequisites
- **Windows** (the scripts are written for PowerShell).
- **Python 3.12** – the virtual environment in `.venv` uses this version.
- **Node.js 20+** – required for the React frontend.
- **Git** – optional, for version control.

## Setup
1. **Clone the repository** (if you haven't already)
   ```powershell
   git clone <repo‑url>
   cd resume-project
   ```
2. **Create the Python virtual environment** (if not present)
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1   # Activate the venv
   pip install -r requirements.txt
   ```
3. **Install Node dependencies for the frontend**
   ```powershell
   cd frontend
   npm install   # or `pnpm install` if you prefer pnpm
   cd ..
   ```

## Running the application
The `run.bat` script starts both the backend (FastAPI) and the frontend (Vite) in separate PowerShell windows.
```powershell
run.bat
```
- The backend will be available at `http://127.0.0.1:8000`.
- The frontend will be served at `http://127.0.0.1:5173` (default Vite port).
- The script writes the process IDs to temporary files so that they can be stopped later.

## Stopping the application
When you are done, execute:
```powershell
stop.bat
```
This will terminate the backend and frontend processes that were launched by `run.bat`.

## Database
The backend uses **SQLite** by default (file `resume.db` created in the `backend/` folder). No additional setup is required. If you need to inspect or edit the database, you can use any SQLite client, e.g.:
```powershell
sqlite3 backend\resume.db
```
*Feel free to replace SQLite with PostgreSQL or another RDBMS – just update the database URL in `backend/app/config.py` and install the appropriate driver.*

## Common commands
| Action               | Command                                 |
|----------------------|------------------------------------------|
| Install Python deps  | `pip install -r requirements.txt`       |
| Install JS deps      | `cd frontend && npm install && cd ..`    |
| Run the app          | `run.bat`                                |
| Stop the app         | `stop.bat`                               |
| Lint / format (Python) | `ruff check .` / `ruff format .`       |
| Lint / format (JS)  | `npm run lint` / `npm run format`       |

## Development tips
- **Backend** – edit files under `backend/app/`. The FastAPI server reloads automatically if you run it with `uvicorn app.main:app --reload` (used by `run.bat`).
- **Frontend** – modify components in `frontend/src/`. Vite provides hot‑module replacement, so changes appear instantly in the browser.
- **Testing** – run `pytest` from the project root after activating the virtual environment.
- **Environment variables** – create a `.env` file in `backend/` if you need to override defaults (e.g., `DATABASE_URL`). The `python-dotenv` package loads it automatically.

---
*If you encounter any issues, check the console output of the two PowerShell windows opened by `run.bat`. Errors are usually printed there and will guide you to missing dependencies or mis‑configurations.*

