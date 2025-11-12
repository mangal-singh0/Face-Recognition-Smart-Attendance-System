# Running Backend and Frontend on Separate Ports

## Quick Start

Run both servers (backend + frontend) on separate ports:

```bash
./run_servers.sh
```

This will start:
- **Backend API**: http://localhost:8000
- **Frontend**: http://localhost:5000

## Manual Start

### Option 1: Using the Script
```bash
chmod +x run_servers.sh
./run_servers.sh
```

### Option 2: Manual Start (Separate Terminals)

**Terminal 1 - Backend API (Port 8000):**
```bash
PORT=8000 MODE=api python3 app.py
```

**Terminal 2 - Frontend (Port 5000):**
```bash
PORT=5000 MODE=full python3 app.py
```

### Option 3: Command Line Arguments

**Backend:**
```bash
python3 app.py 8000 api
```

**Frontend:**
```bash
python3 app.py 5000 full
```

## Port Configuration

- **Backend API**: Port 8000 (default for API mode)
- **Frontend**: Port 5000 (default for full mode)

You can change ports by:
- Setting `PORT` environment variable: `PORT=3000 python3 app.py`
- Passing as first argument: `python3 app.py 3000`

## Access URLs

- **Frontend (Web UI)**: http://localhost:5000
- **Backend API**: http://localhost:8000/api/*
- **Video Feed**: http://localhost:5000/video_feed (frontend only)

## Stopping Servers

If using the script (`run_servers.sh`):
- Press `CTRL+C` in the terminal running the script

If running manually:
- Press `CTRL+C` in each terminal
- Or kill by port: `lsof -ti:5000 | xargs kill -9`
- Or kill by port: `lsof -ti:8000 | xargs kill -9`

## Logs

When using `run_servers.sh`:
- Backend logs: `tail -f backend.log`
- Frontend logs: `tail -f frontend.log`

## Notes

- Both servers share the same MongoDB database
- CORS is enabled for API endpoints to allow cross-origin requests
- The frontend server includes all routes (templates + API)
- The backend server focuses on API endpoints but includes all routes

