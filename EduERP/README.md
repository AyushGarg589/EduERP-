# EduERP

Django ERP for institute, student, and faculty administration.

## Run locally

1. Copy `.env.example` to `.env` and set unique `DJANGO_SECRET_KEY` and
   `DB_PASSWORD` values.
2. For `runserver` over local HTTP, set `DJANGO_DEBUG=True`,
   `DJANGO_SECURE_SSL_REDIRECT=False`, `DJANGO_COOKIE_SECURE=False`,
   `DJANGO_SECURE_HSTS_SECONDS=0`, and leave `DB_ENGINE` empty to use SQLite.
3. Install dependencies: `python -m pip install -r requirements.txt`.
4. Run migrations: `python manage.py migrate`.
5. Create an admin login: `python manage.py createsuperuser`.
6. Start Django: `python manage.py runserver`.

Local development can use SQLite by leaving `DB_ENGINE` empty. `.env` is ignored
by Git; never commit secrets.

## Run with Docker Compose

Docker Desktop must be running. Configure `.env` with valid local secrets, then:

```powershell
docker compose build
docker compose run --rm web python manage.py migrate
docker compose up
```

Open `http://localhost:8000`. PostgreSQL data and user uploads use persistent
Compose volumes. The Compose profile is for local demonstration over HTTP and
explicitly disables HTTPS-only cookies and redirects; do not expose it directly
to the public internet.

## Production deployment

- Set `DJANGO_DEBUG=False`, a new random `DJANGO_SECRET_KEY`, the exact
  `DJANGO_ALLOWED_HOSTS`, and HTTPS `DJANGO_CSRF_TRUSTED_ORIGINS`.
- Configure a managed PostgreSQL database using the `DB_*` variables.
- Set SMTP credentials using `DJANGO_EMAIL_*` variables.
- Use HTTPS at a trusted reverse proxy, keep secure cookies and HTTPS redirects
  enabled, and review HSTS before enabling it for a live domain.
- Run `python manage.py check --deploy` and `python manage.py migrate` as
  deployment steps; run `python manage.py collectstatic --noinput` before
  serving requests.
- Persist `/app/media` or use private object storage. Do not serve user media
  from a public bucket: the application authorizes media requests by institute.
- Keep database and media storage encrypted at rest; student documents may
  contain sensitive identity and academic information.

Do not reuse the development `.env` or its secret key in production.

## Publish a live demo on Render

1. Push the project to GitHub, including the Dockerfile and deployment changes.
   Never push `.env`; provide production values in the Render dashboard.
2. Create a Render Web Service from the repository, select Docker, and set the
   root directory to `EduERP` (the Django project is nested in the repository).
3. Create a managed PostgreSQL database and configure `DB_ENGINE`,
   `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`, and
   `DB_SSLMODE=require` from its connection details.
4. Configure `DJANGO_SECRET_KEY` with a newly generated value,
   `DJANGO_DEBUG=False`, `DJANGO_ALLOWED_HOSTS` with the Render hostname, and
   `DJANGO_CSRF_TRUSTED_ORIGINS` with its `https://` origin. Keep
   `DJANGO_SECURE_SSL_REDIRECT=True` and `DJANGO_COOKIE_SECURE=True`.
5. Run `python manage.py migrate --noinput` as a pre-deploy/one-off command.
   The Docker image collects static files during its build and Gunicorn binds
   to the port supplied by the host.
6. If the demo needs uploaded profiles or documents to survive redeploys,
   attach persistent storage at `/app/media` and verify the app user can write
   there. Configure SMTP separately if invite emails need to be delivered.

The local Docker daemon is not required for a host that builds the image from
GitHub; the host builds the Dockerfile remotely.
