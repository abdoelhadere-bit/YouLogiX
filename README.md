# YouLogiX API

YouLogiX is a small logistics API built with FastAPI and PostgreSQL. The code is split by feature so each folder has one clear job.

## Start the project

1. Copy `.env.example` to `.env` and update the database password if needed.
2. Start the API and database:

   ```bash
   sudo docker compose up -d --build
   ```

3. Open the interactive API guide at <http://localhost:8001/docs>.
4. Check the database connection at <http://localhost:8001/health>.

The API container applies Alembic migrations before it starts. PostgreSQL data is kept in the `postgres_data` Docker volume.

## Main features

- **Zones:** create and manage delivery areas.
- **Senders and recipients:** save the people who send and receive parcels.
- **Drivers:** save drivers and the zones they cover.
- **Parcels:** create, edit, assign and filter parcels. Lists support pages and sorting.
- **Parcel history:** parcel creation and every status change are saved in the history table.
- **Support chatbot:** forwards a question to the existing `customer-support-llm` project's OpenAI-compatible API.

Parcel statuses follow this path: `created` → `collected` → `in_stock` → `in_transit` → `delivered`. The API rejects skipped steps. A driver must cover the parcel's delivery zone.

## Chatbot connection

The existing `customer-support-llm` server exposes the model as `support-client` at `/v1/chat/completions`. By default, the Docker API looks for it at `http://host.docker.internal:8002/v1/chat/completions`. Start the model server on port `8002` and bind it to `0.0.0.0` so the API container can reach it. If you run YouLogiX directly on your computer instead of in Docker, set `CHATBOT_API_URL=http://127.0.0.1:8002/v1/chat/completions` in `.env`. Restart the API after changing the setting.

Send a question to `POST /support/chat`:

```json
{
  "message": "Where is my parcel?"
}
```

The chatbot is a separate service; if it is stopped, the logistics endpoints still work and the chat endpoint returns HTTP 503.

## Where the code lives

Every feature folder uses the same simple pattern:

- `router.py` defines the HTTP addresses.
- `schemas.py` checks incoming and outgoing data.
- `model.py` describes database tables.
- `repository.py` reads and writes database rows.
- `service.py` applies the rules of the feature.
- `mapper.py` turns database objects into API responses.

Shared database settings and error responses live in `app/core/`. Alembic configuration and revision files live in `alembic.ini` and `migrations/`.
