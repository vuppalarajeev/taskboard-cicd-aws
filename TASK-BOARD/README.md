# TaskBoard

A small Flask + SQLite task manager designed to demonstrate a real application in a CI/CD pipeline.

## Features

- Create tasks with a title and optional description
- List tasks and filter by all, active, or completed
- Mark tasks complete or active
- Delete tasks
- JSON REST API
- Health endpoint at `/health`
- Automated pytest coverage

## Project structure

```text
taskboard/
├── app.py
├── requirements.txt
├── Dockerfile
├── .gitignore
├── README.md
├── templates/
│   └── index.html
├── static/
│   └── style.css
└── tests/
    └── test_app.py
```

## Run locally

Python 3.12 is recommended.

```bash
python -m venv .venv
# Windows PowerShell:
.venv\\Scripts\\Activate.ps1
# Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt
python app.py
```

Open `http://localhost:5000`.

## Run tests

```bash
pytest -v
```

## Build and run with Docker

```bash
docker build -t taskboard:local .
docker run -d --name taskboard -p 5000:5000 \
  -v taskboard-data:/app/instance taskboard:local
```

Open `http://localhost:5000`. The named Docker volume keeps the SQLite database when the container is replaced.

Check the health endpoint:

```bash
curl http://localhost:5000/health
```

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/tasks` | List tasks |
| POST | `/api/tasks` | Create a task |
| PATCH | `/api/tasks/<id>` | Update completion status |
| DELETE | `/api/tasks/<id>` | Delete a task |
| GET | `/health` | Container/application health check |

Example create request:

```bash
curl -X POST http://localhost:5000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{"title":"Deploy TaskBoard","description":"Ship the container to AWS"}'
```

## CI/CD notes

The application code and tests are in the repository root. The workflow can install dependencies from `requirements.txt`, run `pytest`, build the root `Dockerfile`, scan the image, push it to ECR, and deploy it.

The app listens on `0.0.0.0:5000`. Set `TASKBOARD_DATABASE` to change the SQLite database location. In Docker, it defaults to `/app/instance/taskboard.db`.
