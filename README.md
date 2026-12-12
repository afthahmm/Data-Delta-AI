# DataDelta AI Pro

Compare two CSV snapshots by record ID or by category. Review the exact mapping before Django computes a result, then export a CSV report. Gemini can suggest a mapping when configured.

![Two-file upload](docs/upload.png)

## Run locally

Use Python 3.12 and Node 24. From the repository root in Windows CMD run

```bat
cd backend
py -3.12 -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py test
python manage.py runserver
```

On Linux or macOS create the environment with `python3.12 -m venv .venv` and activate with `source .venv/bin/activate`. The comparison API needs no database writes. In a second terminal from the repository root run

```sh
cd frontend
npm ci
npm run lint
npm test
npm run build
npm run dev
```

Open the local address printed by Vite. Its development and preview proxies route /api to Django on 127.0.0.1 port 8000.

## Demo walkthrough

1. Pick [September](samples/september_expenses.csv) and [October](samples/october_expenses.csv). Check shared and differing headers, then upload and check both files.
2. Select Category totals. Map Category to Category and Amount to Amount. Review the plan, tick the confirmation and approve. The total increases from 20,500 to 21,300, a difference of 800 or 3.90%. Download the CSV and check the Food row for 6,000 to 7,500.
3. Replace both files with [old students](samples/old_students.csv) and [new students](samples/new_students.csv). Select Record changes, match StudentID and compare Mark. ID 101 changes from 70 to 85, 102 stays unchanged, 103 disappears and 104 appears.
4. Try [different headers](samples/different_students.csv) as the new file and map Mark to Score. Try [duplicate headers](samples/duplicate_headers.csv) to see validation.

[Full workspace](docs/workspace.png) · [Plan approval](docs/review.png) · [Totals and chart](docs/totals.png) · [Zero baseline](docs/zero.png) · [Mobile record report](docs/records.png)

## How it works

React and Papa Parse preview headers locally. Django REST Framework validates both files again. Each V2 POST is multipart with old_file and new_file. The legacy GET /api/health/ and POST /api/upload/ remain available.

| Path | Additional form fields | Output |
| --- | --- | --- |
| /api/v2/schema/ | None | Column names and row counts |
| /api/v2/suggest/ | question | Validated suggestion or manual fallback |
| /api/v2/compare/ | plan as JSON, approved=true | Python-calculated summary, details and warnings |

The allowlist in [mvp_v2.py](backend/data_comparison/services/mvp_v2.py) maps fields to internal names before calling existing pandas services. No model-generated code runs. Recharts loads on demand for grouped reports. The table and export preserve decimal strings. Charts use approximate browser numbers and are omitted above 100 categories or outside the safe range.

- Each UTF-8 CSV may have a BOM, 2–200 unique named columns, up to 10,000 data rows and 20 MiB. Empty lines are skipped. Invalid quoting and uneven rows fail validation.
- Record IDs are trimmed strings. Leading zeroes matter. Missing or duplicate IDs fail. Map up to 30 field pairs. A removed ID means it was absent in the new file.
- Use plain decimal amounts with up to 16 integer and 6 fractional digits. Category sets must match. Difference equals new minus old. Divide by old and multiply by 100 for percentage change. Zero gives N/A and negative baselines produce a warning.
- CSV export quotes cells and guards formula-like values. Import ID columns as text in spreadsheet software to preserve leading zeroes.

## Privacy and deployment

Use fictional data only. This anonymous demo uses a confirmation checkbox and per-process throttling. It has no authenticated authorization. Requests resend both files. Django may temporarily spool large uploads to disk. The app does not retain reports. Set request size limits and shared rate limits at the hosting edge before public use.

For optional Gemini support install `pip install -r requirements-ai.txt` and configure GEMINI_API_KEY and GEMINI_MODEL on the server. Only the question and column names go to the provider. Keep sensitive data out of both. Without configuration use the manual flow.

For an existing Render Python service set root to backend. Build with `pip install -r requirements.txt && python manage.py collectstatic --noinput` and start with `gunicorn datadelta_backend.wsgi:application --bind 0.0.0.0:$PORT`. Use the optional requirements file for AI. Set DJANGO_DEBUG=false, a private random DJANGO_SECRET_KEY, DJANGO_ALLOWED_HOSTS to the backend hostname and CORS_ALLOWED_ORIGINS and CSRF_TRUSTED_ORIGINS to the exact HTTPS frontend origin. Only run behind a trusted proxy that sets X-Forwarded-Proto.

For the existing Vercel project use frontend, npm run build and dist. Set VITE_API_BASE_URL to the HTTPS backend origin without a trailing slash. All VITE variables are public. Verify health, both demo flows, invalid uploads and downloads on the existing domain after deployment.

## Development notes

Days 18–21 added the comparison API, totals and chart. Days 22–24 covered suggestions, validation and approval. Days 25–27 added manual fallback, explanations and guarded exports. Days 28–30 covered regression testing, deployment settings and this demo. The bundled expense samples include blank lines, which prompted a parser regression test. Live hosting and real-provider verification remain separate from local tests.

### Single-service demo

Alternatively use a Python 3.12 service with Node 24 at the repository root. Build with `sh build-demo.sh` and start with `sh backend/start-demo.sh`. WhiteNoise serves the Vite build and requests stay on the same origin. Leave VITE_API_BASE_URL unset. Render provides RENDER_EXTERNAL_HOSTNAME. For other hosts set DJANGO_ALLOWED_HOSTS. Terminate HTTPS at a trusted reverse proxy. Without a persistent DJANGO_SECRET_KEY the demo generates a temporary key at startup and signed state expires on restart.

### Personal Gemini setup

Create a key using your own [Google AI Studio account](https://aistudio.google.com/apikey). In an activated local Python environment run

```sh
cd backend
python -m pip install -r requirements-ai.txt
python setup_gemini.py
python manage.py runserver
```

Enter the key at the hidden prompt. Choose a text model from your account. The script makes one potentially billable check with fictional column names before saving to the Git-ignored backend/.env.gemini. It refuses to overwrite existing settings. Keep this file private. For hosted deployments set both GEMINI_API_KEY and GEMINI_MODEL in the server secret manager. The single-service build installs the SDK automatically. Protect the suggestion endpoint with authentication and quota controls before enabling a paid key on a public server.
