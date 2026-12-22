# RecipeHub backend

This Flask service provides image-to-recipe inference and a server-side Gemini proxy. It is not self-contained: the Inverse Cooking vocabularies and a compatible model checkpoint are required, and the checkpoint is downloaded from the upstream URL in `flaskapp.py` on first startup.

## Required files

Place the vocabulary files at:

```text
recipeBackend/data/ingr_vocab.pkl
recipeBackend/data/instr_vocab.pkl
```

The server downloads `modelbest.ckpt` into that directory. Vocabulary files and trained model artifacts are not included in this repository. Only use trusted pickle files and verify that the model and vocabulary licenses permit your intended commercial use.

## Local setup

Use Python 3.8+ in an isolated virtual environment:

```sh
cd recipeBackend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python flaskapp.py
```

The API listens on port `8000`. Configure the app with that service's reachable base URL from **Profile → Backend URL**. A local emulator or device may need a host address other than `localhost`.

To enable the cooking assistant, set `GEMINI_API_KEY` in the server environment before startup. The key must remain server-side; do not add it to Flutter code or commit it to the repository.

## API

- `POST /predict` — multipart form field `file` containing an image; returns `status`, `title`, `ingredients`, and `instructions`.
- `POST /chat` — JSON body `{"message":"..."}`; returns `{"response":"..."}`.
- `GET /health` — process health check.

## Production requirements

The sample server has no user authentication, subscription entitlement checks, or request quotas. Do not expose it directly to the public internet as a paid service. Set `CORS_ALLOWED_ORIGINS` to a comma-separated allowlist for browser clients, and put the service behind a production API gateway or reverse proxy with HTTPS, authentication, rate limiting, image-size controls, observability, and budget alerts. Add a readiness check that verifies model artifacts and inference health before routing traffic.
