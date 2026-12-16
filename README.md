# PenPal

A desktop app for finding pen pals. You sign up, pick your interests, see suggested users and mutual friends, and send or accept friend requests.

## How it works

PenPal has three parts that run on your computer:

```
PyQt5 desktop app  --HTTP-->  Flask API server  --SQL-->  MySQL database
(penpalmain.py)               (BACKEND/server.py)         (penpaldbaccount)
                              http://127.0.0.1:5000        localhost:3306
```

- **`penpalmain.py`**: the desktop window (PyQt5). It starts the server for you when it opens and stops it when you close the app.
- **`BACKEND/server.py`**: Flask API for signup, login, friends and interests. Passwords are hashed with Argon2.
- **MySQL**: stores users, interests, friend requests and friendships. XAMPP's MySQL works with no extra setup.

You do **not** need Apache or PHP. From XAMPP you only need **MySQL**.

## Folder structure

| Path | What it is |
|---|---|
| `penpalmain.py` | App entry point; connects all the pages |
| `FRONTEND/` | One file per screen (log in, sign up, main page, friends, settings…) |
| `BACKEND/server.py` | Flask API used by the app |
| `BACKEND/penpaldbaccount.sql` | **Database to import**: tables plus sample accounts |
| `BACKEND/penpaldb.sql` | Older, empty version of the database (not used by the app) |
| `BACKEND/recomMENUCODE.py` | Early console prototype of the friend recommender (not used by the app) |
| `resources/`, `PenpalFE/` | Images used by the UI |
| `TESTING/` | PDF of sample accounts and their passwords |
| `penpalmain.spec` | PyInstaller recipe for building `penpalmain.exe` |

## Requirements

- Windows
- Python 3.10 or newer (tested on 3.12)
- XAMPP (for MySQL) **or** any MySQL / MariaDB server

## Setup (first time only)

### 1. Start MySQL in XAMPP

Open the **XAMPP Control Panel** and click **Start** next to **MySQL** (Apache is optional, but you need it to use phpMyAdmin in step 2).

> If MySQL won't start and the log says port 3306 is in use, another MySQL is already running.
> See [Troubleshooting](#troubleshooting).

### 2. Import the database

**Option A: phpMyAdmin**
1. Start **Apache** in XAMPP too, then open http://localhost/phpmyadmin
2. Click **Import**, choose `BACKEND/penpaldbaccount.sql`, then click **Import** (or **Go**).
3. A database named `penpaldbaccount` with 4 tables appears on the left.

**Option B: command line**
```powershell
C:\xampp\mysql\bin\mysql.exe -u root < BACKEND\penpaldbaccount.sql
```

The SQL file creates the `penpaldbaccount` database itself, so you don't need to create it first.
Import it only once. Importing it again fails because the tables already exist; to start fresh, drop the database first.

### 3. Create a virtual environment and install packages

From the project folder, in PowerShell:

```powershell
python -m venv venv
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Running the app

Each time you want to use it:

1. Start **MySQL** in XAMPP.
2. In PowerShell, in the project folder:
   ```powershell
   Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
   .\venv\Scripts\Activate.ps1
   python penpalmain.py
   ```

The app starts the Flask server for you. If the server can't start (usually because MySQL is off or the database isn't imported), the app shows an error message instead of opening.

### Sample accounts

The database already has sample users. Their passwords are listed in `TESTING/PENPAL 20 MADE UP ACCOUNTS FOR TESTING.pdf`. For example:

| Username | Password |
|---|---|
| `traveler_jay24` | `Journey@123` |
| `foodie_mika89` | `YumFood#89` |

You can also create your own account from the Sign Up screen. Passwords need 8+ characters, a number, an uppercase letter and a symbol.

## Database settings

By default the server connects with XAMPP's settings: host `localhost`, port `3306`, user `root`, no password, database `penpaldbaccount`.

If your MySQL is set up differently, set these environment variables in the same PowerShell window **before** `python penpalmain.py`:

| Variable | Default |
|---|---|
| `PENPAL_DB_HOST` | `localhost` |
| `PENPAL_DB_PORT` | `3306` |
| `PENPAL_DB_USER` | `root` |
| `PENPAL_DB_PASSWORD` | *(empty)* |
| `PENPAL_DB_NAME` | `penpaldbaccount` |

Example:
```powershell
$env:PENPAL_DB_PORT = "3307"
python penpalmain.py
```

These variables only last for that PowerShell window.

## Running only the server (for testing the API)

```powershell
python BACKEND\server.py
```

Then open http://127.0.0.1:5000/sample in a browser. It should show `I AM A SAMPLE GET ENDPOINT`.

## Troubleshooting

**XAMPP MySQL won't start: port 3306 is in use**
Another MySQL (for example a standalone *MySQL Server 9.x* Windows service) is already using port 3306. Pick one:
- **Stop the other MySQL while you use PenPal.** Open PowerShell **as Administrator** and run `net stop MySQL96` (replace with your service name; find it in `services.msc`). Run `net start MySQL96` later to turn it back on.
- **Run XAMPP MySQL on another port.** In XAMPP, click MySQL **Config > my.ini**, change both `port=3306` lines to `port=3307`, save, then start MySQL. Before running the app, set `$env:PENPAL_DB_PORT = "3307"`. For the command-line import, add `-P 3307`.
- **Use the other MySQL instead of XAMPP.** Import `BACKEND/penpaldbaccount.sql` into it (for example with MySQL Workbench), then set `PENPAL_DB_PASSWORD` (and `PENPAL_DB_USER` if it isn't `root`).

**`Unknown database 'penpaldbaccount'`**
The database hasn't been imported yet. Do [step 2](#2-import-the-database).

**`Can't connect to MySQL server on 'localhost:3306'`**
MySQL isn't running. Start it in XAMPP.

**`Access denied for user 'root'@'localhost'`**
Your MySQL root has a password. Set `$env:PENPAL_DB_PASSWORD = "..."`.

**`.\venv\Scripts\Activate.ps1 cannot be loaded because running scripts is disabled`**
Run `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process` first. It only affects that window.

**`ModuleNotFoundError: No module named 'PyQt5'` (or flask, mysql…)**
The venv isn't active, or packages aren't installed. Activate the venv and run `pip install -r requirements.txt`.

**Port 5000 already in use**
An old server is still running. Close it from Task Manager (a `python.exe` process) or restart the terminal.

## Building the .exe (optional)

```powershell
pip install pyinstaller
pyinstaller penpalmain.spec
```

The output goes to `dist/`. The .exe still needs MySQL running, and it starts the server with the system `python`, so that Python must have the packages from `requirements.txt` installed. The `build/` and `dist/` folders are not tracked in git.
