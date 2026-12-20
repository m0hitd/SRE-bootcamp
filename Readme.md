# Students API

A small REST API for managing student records, built with Flask and backed by Postgres.

## Endpoints

All student routes live under `/api/v1`. The full spec is in `openapi.yaml`.

| Method | Path | What it does |
|--------|------|--------------|
| GET | `/healthcheck` | Confirms the service is running |
| POST | `/api/v1/students` | Adds a student (`name` is required) |
| GET | `/api/v1/students` | Lists all students |
| GET | `/api/v1/students/<id>` | Gets one student |
| PUT | `/api/v1/students/<id>` | Updates the fields you send |
| DELETE | `/api/v1/students/<id>` | Deletes a student |

## Local setup

You need Python 3.12 or newer, Git, and Docker Desktop.

1. Clone the repo and open the folder:

   ```bash
   git clone https://github.com/m0hitd/SRE-bootcamp.git
   cd SRE-bootcamp
   ```

2. Create and activate a virtual environment.

   PowerShell:

   ```powershell
   python -m venv venv
   venv\Scripts\Activate.ps1
   ```

   macOS or Linux:

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Install the dependencies:

   ```bash
   make install
   ```

4. Start Postgres in Docker:

   ```bash
   docker run --name sre-postgres -e POSTGRES_USER=student -e POSTGRES_PASSWORD=student -e POSTGRES_DB=students -p 5432:5432 -d postgres:16
   ```

   If the container already exists, run `docker start sre-postgres` instead.

5. Create your config file. Copy `.env.example` to `.env` and fill in the values. `.env` is ignored by Git, so your settings stay local.

   ```bash
   cp .env.example .env
   ```

   On PowerShell, use `copy .env.example .env`.

6. Create the student table:

   ```bash
   make migrate
   ```

7. Start the API:

   ```bash
   make run
   ```

   The API is now at `http://localhost:5000`. Try `http://localhost:5000/healthcheck`.

## Configuration

Settings are read from environment variables, or from `.env` if it exists.

| Variable | Default | Purpose |
|----------|---------|---------|
| `DATABASE_URL` | none (required) | Postgres connection string |
| `PORT` | `5000` | Port the API listens on |
| `DEBUG` | `false` | Enables Flask debug mode when `true` |
| `LOG_LEVEL` | `INFO` | Logging level, such as `DEBUG` or `WARNING` |

## Running tests

The tests use a separate database called `students_test` so they never touch your real data. Create it once:

```bash
docker exec sre-postgres psql -U student -d students -c "CREATE DATABASE students_test;"
docker exec sre-postgres psql -U student -d students_test -c "CREATE TABLE students (id SERIAL PRIMARY KEY, name TEXT NOT NULL, age INTEGER, course TEXT);"
```

Then run:

```bash
make test
```

## Makefile targets

| Target | What it does |
|--------|--------------|
| `make install` | Installs the packages in `requirements.txt` |
| `make migrate` | Creates the student table |
| `make run` | Starts the API |
| `make test` | Runs the test suite |

On Windows, `make` needs to be installed separately, for example with Chocolatey (`choco install make`) from an administrator terminal. You can also run the commands in the Makefile directly, such as `python app.py`.

## Project layout

- `app.py`: the Flask application
- `migrate.py`: applies SQL migrations
- `migrations/`: SQL schema files
- `tests/`: unit tests
- `openapi.yaml`: API specification
- `requirements.txt`: Python dependencies
- `Makefile`: common commands