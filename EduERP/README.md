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
