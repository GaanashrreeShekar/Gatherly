# Gatherly

**Gatherly – Smart Event Management and Registration Platform**  
*Discover Events. Connect. Celebrate.*

Starter repository for the Gatherly platform. This initial setup provides a modular Flask API foundation, React workspace layout, MySQL configuration, and test locations. Product features are intentionally not implemented yet.

## Structure

- `backend/`: Flask API and Python dependencies.
- `backend/app/`: application factory and future API, model, and service modules.
- `backend/tests/`: pytest backend tests and fixtures.
- `database/`: database scripts and schema documentation.
- `frontend/`: React client application.
- `tests/selenium/`: browser automation tests.
- `tests/`: cross-application/automation test organization.

## Prerequisites

Python 3.10+, Node.js/npm, and MySQL 8+.

## Backend setup

From the repository root, create and activate a virtual environment:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
Copy-Item .env.example .env
```

Edit `.env` with unique secret keys and your MySQL credentials. Create a MySQL database named `gatherly` and ensure the configured user has access. The connection uses SQLAlchemy's `mysql+pymysql` driver.

Run the API:

```powershell
cd backend
python run.py
```

Health endpoint: `http://127.0.0.1:5000/api/health`.

Run backend tests from the repository root with `pytest backend/tests`.

## Frontend setup

The React/Vite client lives in `frontend/`. In one PowerShell window, start the configured Flask/MySQL backend using the Backend setup steps above. In a second window, run:

```powershell
cd frontend
Copy-Item .env.example .env
npm install
npm run dev
```

Open `http://localhost:5173`. The frontend's `VITE_API_BASE_URL` defaults to `http://127.0.0.1:5000/api`; update it in `frontend/.env` if the backend uses a different address. Build the client with `npm run build` from `frontend/`.

## API testing

Import the API base URL (`http://127.0.0.1:5000`) into Postman and call `/api/health` to check connectivity. Selenium browser tests belong under `tests/selenium/`.

## Configuration

`.env.example` documents required local settings. Never commit `.env`; it is excluded by `.gitignore`.

## Docker deployment

Docker Compose runs MySQL, the Flask API, and the production React build. Copy `.env.docker.example` to `.env.docker`, replace all placeholder credentials/secrets with strong unique values, and run these commands from the repository root:

```powershell
Copy-Item .env.docker.example .env.docker
docker compose --env-file .env.docker up --build -d
docker compose --env-file .env.docker ps
```

Open `http://localhost:8080`. The frontend calls `/api` on its own origin; its Nginx container forwards those requests to Flask over the private Compose network. The backend connects to MySQL using hostname `database`. MySQL is not published to the host. Its data persists in the `mysql_data` Docker volume.

Check startup logs with `docker compose --env-file .env.docker logs -f database backend frontend`. Stop containers while retaining database data with `docker compose --env-file .env.docker down`. Do not use `down -v` if you want to keep the database volume.
