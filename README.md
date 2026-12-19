# IoT Platform

A platform for connecting Modbus TCP and MQTT devices, collecting their measurements on a schedule and reading them back over a REST API.

This is a personal project in progress. The backend talks to devices and databases; the web UI is a prototype that still shows sample data. See [Current state](#current-state).

## How it works

```
Modbus TCP devices ──┐                       ┌── PostgreSQL  (devices, connection settings, status)
                     ├── FastAPI backend ────┤
MQTT broker ─────────┘                       └── MongoDB     (measurements)
```

1. Devices and their connection settings are stored in PostgreSQL.
2. `POST /device/{dev_id}/connect` loads a device, picks the handler for its protocol and opens the connection.
3. Once connected, a scheduled job stores the device's values in MongoDB every 5 seconds.
4. `POST /device/{dev_id}/disconnect` closes the connection and stops the job.

Device status (offline, online, error, connecting) is written to PostgreSQL along the way.

### Protocols

Each protocol is a class behind a common interface, `CommProtocol`, and `DeviceManager` chooses between them.

- **Modbus TCP:** reads three holding registers starting at address 0 from unit 1, and stores them as temperature, humidity and pressure.
- **MQTT:** subscribes to the broker and expects topics in the form `devices/{device_id}/{measurement}` with a numeric payload.

## Tech stack

- **Backend:** Python 3.11+, FastAPI, Pydantic, asyncpg, Motor, pymodbus, paho-mqtt, APScheduler
- **Frontend:** React 19, TypeScript, Vite, TanStack Router, Tailwind CSS, Radix UI, Recharts, React Hook Form, Zod
- **Databases:** PostgreSQL, MongoDB

## Project structure

```
backend/
  main.py             FastAPI application
  routers/            API endpoints
  device_manager/     protocol handlers, device manager, job scheduler
  crud/               PostgreSQL and MongoDB queries
  model/              Pydantic models
  mqtt/main.py        simulator that publishes sample MQTT measurements
  api_gateway/main.py experimental API gateway, not needed to run the backend
frontend/             React web UI
```

## Running locally

You need Python 3.11+, [uv](https://docs.astral.sh/uv/), Node.js with npm, and running PostgreSQL and MongoDB instances. An MQTT broker is needed only for MQTT devices.

### Configuration

The backend reads these environment variables, for example from a `.env` file in the repository root:

| Variable | Purpose |
| --- | --- |
| `MONGO_CON_STRING` | MongoDB connection string |
| `POSTGRES_HOST` | PostgreSQL host |
| `POSTGRES_PORT` | PostgreSQL port |
| `POSTGRES_DB` | PostgreSQL database name |
| `POSTGRES_USER` | PostgreSQL user |
| `POSTGRES_PASSWORD` | PostgreSQL password |

MQTT broker addresses are stored per device in PostgreSQL.

### Database

The repository has no schema or migration script yet. The backend expects the tables `devices`, `supported_protocols`, `modbus_settings` and `mqtt_settings` in the `public` schema. The queries in `backend/crud/devices.py` show the columns they use.

### Backend

Run from the repository root:

```sh
uv sync
uv run uvicorn backend.main:app --reload
```

The API runs at `http://127.0.0.1:8000`, with interactive documentation at `/docs`.

### Frontend

The helper file `frontend/src/lib/utils.ts` is missing from the repository, because the `lib/` rule in `.gitignore` excludes it. Create it first:

```ts
import { clsx, type ClassValue } from "clsx"
import { twMerge } from "tailwind-merge"

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}
```

Then:

```sh
cd frontend
npm ci
npm run dev
```

The UI runs at `http://localhost:5173`.

### MQTT simulator

`backend/mqtt/main.py` publishes sample temperature, humidity and pressure values every 5 seconds. Set the broker address at the top of the file, then run:

```sh
uv run python -m backend.mqtt.main
```

## API

| Method | Path | Description |
| --- | --- | --- |
| `GET` | `/devices` | List registered devices |
| `GET` | `/devices/active/` | List connected devices |
| `GET` | `/device/{dev_id}` | Device details with its measurements |
| `GET` | `/device/{dev_id}/{measurement}` | Stored records for one device; `{measurement}` is the MongoDB field to return, such as `measurements.temperature` |
| `POST` | `/device/{dev_id}/connect` | Connect a device and start collecting data |
| `POST` | `/device/{dev_id}/disconnect` | Disconnect a device and stop collecting data |

## Current state

- The web UI shows sample devices and chart data and does not call the API yet.
- Devices cannot be created, edited or deleted through the API, so they have to be added directly in PostgreSQL.
- Data flows from devices to the platform only. Writing values to devices is not implemented.
- There is no user login or access control, so run it only on a trusted network.
