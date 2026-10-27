# Chat_app_using_django

## Run locally

From the `djangochat` directory, install Django if it is not already available
with `python -m pip install Django`, then run:

```powershell
python manage.py migrate
python manage.py runserver
```

The local development settings use `DEBUG=True` and a development-only secret
key. For deployment, set `DJANGO_DEBUG=False`, `DJANGO_SECRET_KEY` to a
private random key, and `DJANGO_ALLOWED_HOSTS` to a comma-separated list of
hostnames.

Run the chat app tests with:

```powershell
python manage.py test chat
```