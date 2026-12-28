# Northstar

A responsive Django account portal with registration, sign-in, a private dashboard, editable profile details, password changes, password recovery, and a private account overview.

## Run locally

Python 3.13 or newer is recommended.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/. In development, password-reset email is printed to the runserver console.

## Checks

```powershell
python manage.py check
python manage.py test
```

## Production setup

Set environment variables in the hosting provider's secret/configuration panel; do not commit a production `.env` file.

- Set `DJANGO_DEBUG=False`.
- Set `DJANGO_SECRET_KEY` to a new, long, randomly generated secret.
- Set `DJANGO_ALLOWED_HOSTS` to the exact hostnames serving the app, comma-separated.
- Set `DJANGO_CSRF_TRUSTED_ORIGINS` to the site's full HTTPS origin(s), comma-separated.
- Configure `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS`, and `DEFAULT_FROM_EMAIL` with a real email provider so password recovery works.
- Ensure the host terminates HTTPS and forwards `X-Forwarded-Proto: https`.
- Use persistent storage and backups for `db.sqlite3`, or configure a managed production database before running multiple app instances.
- Run `python manage.py migrate` and `python manage.py collectstatic --noinput` as part of deployment.
- Run `python manage.py check --deploy` against the final production environment.

Static assets are served by WhiteNoise. The development server and SQLite database are for local development; production hosting, domain registration, email-provider credentials, and database provisioning must be configured with the chosen provider.
