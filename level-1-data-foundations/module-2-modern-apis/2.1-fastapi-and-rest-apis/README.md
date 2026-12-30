# 2.1-fastapi-and-rest-apis

Capstone work for **fde-capstone-aakash-raj** — 2.1-fastapi-and-rest-apis

## Overview
A multi-database Ticket & Engineer Management REST API built with **FastAPI**, **SQLite**, **LadybugDB**, and **TinyDB**. The service demonstrates polyglot persistence by combining relational transactional storage (`SQLite`), graph-based service ownership and escalation hierarchies (`LadybugDB`), and a pre-joined document read model (`TinyDB`) for fast API responses.

## Architecture & Database Roles
- **SQLite (`sqlite_database`):** Stores transactional `TICKETS` and append-only `TICKET_LOGS` audit history using `ON CONFLICT` upserts and checks real-time engineer availability (`OPEN` / `IN_PROGRESS` active tickets).
- **LadybugDB (`ladybug_database`):** Models `ENGINEER` and `SERVICE` nodes along with `REPORTS_TO` and `OWNED_BY` relationships to auto-assign available service owners to new tickets and resolve escalation managers.
- **TinyDB (`tinydb_database`):** Acts as a synchronized JSON read model (`frontend_feed.json` / `tickets_feed` table) combining SQLite ticket logs with LadybugDB escalation managers for instant read queries.
- **FastAPI (`api_server`):** Exposes modular `APIRouter` endpoints (`/ticket` and `/engineer`) with Pydantic request/response validation.

## Features
- **Automated Engineer Assignment:** When creating a new ticket (`ticket_id=None`), queries LadybugDB for valid owners of the target `service_name` and checks SQLite to assign an engineer with zero active tickets.
- **Preserve Engineer on Updates:** When updating an existing ticket (`ticket_id` provided) without `engineer_id` or `engineer`, retains the ticket's currently assigned engineer from its latest log entry.
- **Transactional Ticket & Log Upserts:** Inserts or updates `TICKETS` and creates corresponding `TICKET_LOGS` entries atomically within a single SQLite transaction.
- **Graph Hierarchy & Ownership Management:** Dynamically creates or updates `ENGINEER` nodes and links `REPORTS_TO` manager chains and `OWNED_BY` service assignments in LadybugDB.
- **Automatic Read-Model Sync:** Refreshes `frontend_feed.json` in TinyDB automatically after every ticket or engineer write operation.
- **Modular Routing & Validation:** Uses `APIRouter` prefixes (`/ticket`, `/engineer`) and Pydantic v2 models (`schema_ticketcreate`, `schema_engineercreate`).

## Project Structure
```text
2.1-fastapi-and-rest-apis/
├── README.md
└── restapi.py              # FastAPI app, database classes, and business logic
```

## Prerequisites
- Python 3.9+
- `fastapi`
- `uvicorn`
- `pydantic`
- `tinydb`
- `ladybug`

Install dependencies:
```bash
pip install fastapi uvicorn pydantic tinydb ladybug
```

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/ticket/all` | Fetch all pre-joined ticket records from TinyDB (`tickets_feed`). |
| `GET` | `/ticket/{ticket_id}` | Fetch all log records for a specific `ticket_id`. |
| `POST` | `/ticket/create/` | Create a new ticket (auto-assigns an available service owner) or append a status update to an existing `ticket_id`. |
| `POST` | `/engineer/create/` | Add or update an engineer node in LadybugDB with optional `manager_id` and `service_id` (`101`–`105`) links. |

### Sample Payloads

**Create a New Ticket (`POST /ticket/create/`)**
```json
{
  "title": "Redis Cache Timeout",
  "service_name": "auth-service",
  "ticket_comments": "Investigating memory spike"
}
```

**Add an Engineer (`POST /engineer/create/`)**
```json
{
  "engineer_id": 4,
  "engineer_name": "Mohan",
  "engineer_role": "Backend Engineer",
  "manager_id": 2,
  "service_id": 102,
  "engineer_working": true
}
```

## How to Run
1. **Install Dependencies**
   ```bash
   pip install fastapi uvicorn pydantic tinydb ladybug
   ```

2. **Start the FastAPI Server**
   Run Uvicorn from inside `level-1-data-foundations/module-2-modern-apis/2.1-fastapi-and-rest-apis/`:
   ```bash
   uvicorn restapi:app --reload
   ```

3. **Explore Interactive API Docs**
   Open `http://127.0.0` in your browser to test endpoints directly via Swagger UI.

## Notes
- **Local Database Artifacts:** Running the app generates `transactions_db.db`, `ogg_hierarchy`, and `frontend_feed.json` locally. Ensure these runtime database files are listed in `.gitignore` before pushing to GitHub.
- **Seeded Mock Services:** On startup, `initialize_db()` seeds services `101` (`billing-api`), `102` (`auth-service`), `103` (`system engineer`), `104` (`network engineer`), and `105` (`data engineer`).

## Tasks
- [X] Complete assignment
- [X] Add notes
- [X] Submit for review
