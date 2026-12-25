## Local development

### Prerequisites

- Docker with the compose plugin. `docker compose version` should print a version.
- make
- bash

Not sure what you have? Run `make tools`. It installs what is missing on Debian, Ubuntu, Fedora, macOS, and WSL.

Windows users should install Docker Desktop with WSL integration turned on, then run every command inside a WSL terminal. On native Windows, make runs recipes through cmd.exe, and the scripts in this repo will not work there

### First run

1. Run `make env`. This creates `.env` from `.env.example`. Change `POSTGRES_PASSWORD` before you go further.
2. Run `make api-run`. This starts Postgres, waits until it is healthy, applies any new migrations, and starts the API container.
3. Check that the API is up: `curl http://localhost:5000/healthcheck`

### Make targets

| Target | What it does |
| --- | --- |
| `make tools` | Installs docker, docker compose, and make if they are missing |
| `make env` | Creates `.env` if it does not exist |
| `make db-up` | Starts Postgres and waits until it is healthy |
| `make db-migrate` | Starts the database if needed, then applies new migrations |
| `make api-build` | Builds the API image |
| `make api-run` | Runs `db-migrate`, then starts the API container |
| `make test` | Recreates the `students_test` database, applies migrations to it, then runs the tests. Needs `make install` first |
| `make lint` | Checks the Python code with ruff. Needs `make install` first |
| `make docker-push` | Builds the API image and pushes it. Set `IMAGE_NAME` and `VERSION`, and log in to the registry first |
| `make down` | Stops all containers and keeps the database data |
| `make logs` | Follows the logs for all containers |
| `make reset` | Stops all containers and deletes the database volume |

The order that matters is `make tools`, then `make env`, then `make api-run`. The other targets run the steps they need, so you can call any of them on their own.

Every target is safe to repeat. Running `make api-run` a second time does not reapply migrations that already ran, and it only restarts a container when its image or settings changed.

## CI

`.github/workflows/ci.yml` builds the API, runs the tests, lints the code, and pushes the image to `ghcr.io/<owner>/sre-bootcamp-api`, tagged `1.0.<run number>`. It runs on a self-hosted Linux runner when a push to `main` changes something in `code/`, or when you start it from the Actions tab.
