# ReelRadar

A modern, dark-cinematic movie discovery and personal watchlist application. This repository is being built incrementally as a 15-day DevOps capstone.

## Day 1 status — Version 1.0 foundation

Current implementation:
- Flask application factory.
- Development/staging/production configuration classes.
- Responsive ReelRadar UI shell with local sample presentation data.
- `/health` endpoint.
- Basic pytest tests.

The movie cards are presentation-only sample data on Day 1. Catalogue persistence, search, authentication, and watchlist behavior are scheduled for Day 2 and later.

## Requirements

- macOS
- Python 3.11 or newer
- Git

## Local setup

```bash
git clone <your-repository-url>
cd reelradar-devops

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt

cp .env.example .env
```

Edit `.env` and replace `SECRET_KEY` with a local random value. Do not commit `.env`.

Generate a local key with:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the output into `.env` as `SECRET_KEY=...`.

## Run the application

```bash
flask --app 'app:create_app()' run --debug
```

Open http://127.0.0.1:5000.

## Verify health

```bash
curl -i http://127.0.0.1:5000/health
```

Expected response is HTTP 200 with JSON containing `"status":"ok"` and `"application":"reelradar"`.

## Run tests

```bash
pytest -q
```

## Environment configuration

`APP_ENV` selects the configuration class: `development`, `staging`, or `production`. Day 1 only establishes the configuration structure. Separate databases, Kubernetes namespaces, Helm values, and controlled releases are implemented in later milestones.

Do not expose Flask's development server to the public internet. Do not use debug mode in staging or production.

## Project roadmap

- v1.0: Single-tier Flask application.
- v2.0: PostgreSQL, Docker Compose, GitHub Actions and GHCR.
- v3.0: Three-tier application on kind with Helm.
- v4.0: Terraform, Floci and Argo CD.
- v5.0: Small multi-service deployment with Prometheus and Grafana.

## License and artwork

The Day 1 poster artwork is CSS-generated decorative artwork. The project does not stream video and does not depend on a paid movie API.
