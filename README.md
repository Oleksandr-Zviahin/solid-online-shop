# solid-online-shop
Test-home task from solid.

## How to run
Requirements: python 3.13(tested on this version, could work with 3.12), Docker. Run every command from the repository root.

### 1. Start PostgreSQL via docker for test purpose(optional for case if you don't have it)

```bash
docker run -d \
  --name solid-shop-postgres \
  -e POSTGRES_USER=shop \
  -e POSTGRES_PASSWORD=shop \
  -e POSTGRES_DB=shop \
  -p 5432:5432 \
  -v solid-shop-pgdata:/var/lib/postgresql/data \
  postgres:17-alpine
```

### 2. Install dependencies

```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install poetry
poetry install
```

### 3. Configure

The default settings match the PostgreSQL command above, so this step is optional.
To change a setting, copy `.env.example` to `.env` and edit it:

```bash
cp .env.example .env
```

### 4. Apply the database migrations

```bash
flask --app src/shop migrate
```

### 5. Start the server

```bash
flask --app src/shop run --port 5555
```

Check that the service is up:

```bash
curl http://localhost:5555/health
```

## How to run the tests
Complete steps 1–3 above first: PostgreSQL must be running and the virtual environment
must be active.
The tests create their own temporary database and drop it afterwards, so the `shop`
database is not touched.
All works with simple command:

```bash
pytest
```
