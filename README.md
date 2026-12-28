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
- Configure a managed PostgreSQL database and set `DATABASE_URL`. The app intentionally refuses to start in production without this persistent database; Vercel's function filesystem must not be used for user accounts.
- Run `python manage.py migrate` as part of deployment. Vercel collects static assets automatically.
- Run `python manage.py check --deploy` against the final production environment.

Static assets are served by WhiteNoise. The development server and SQLite database are for local development; production hosting, domain registration, email-provider credentials, and database provisioning must be configured with the chosen provider.

## Deploy to Vercel

1. Import [the GitHub repository](https://github.com/shikharsingh0109/Auth-project-) into Vercel. Vercel detects Django from `manage.py`, serves collected static assets from its CDN, and uses `AuthenticationProject/wsgi.py` for the Python function.
2. Add a managed PostgreSQL integration (for example, Neon) and confirm it provides `DATABASE_URL` to the deployment.
3. Add `DJANGO_SECRET_KEY` (generate a unique value with `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`), set `DJANGO_DEBUG=False`, and configure SMTP environment variables for password recovery.
4. Add a custom domain to `DJANGO_ALLOWED_HOSTS` if you use one. The Vercel deployment URL and production URL are also accepted automatically.
5. Production builds run `python manage.py migrate --noinput` before deployment. Preview builds skip migrations. Check the Vercel build logs to confirm migrations completed; each later schema change is applied during its production build.

Vercel CLI deployment requires signing in with `vercel login`. Keep Vercel environment values in its project settings; never commit them.
