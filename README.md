# Chat_app_using_django

## Current features

- Email and password account registration and sign-in.
- Private one-to-one conversations between registered accounts.
- Public group rooms, retained from the original application.
- Message polling with bounded history and incremental updates.

To find a private chat, sign in and enter the other account's email on the
dashboard. Public rooms are visible to signed-in users. Email ownership is not
verified, and phone-number verification, media sharing, read receipts, and
push notifications are not implemented.

## Run locally

From the `djangochat` directory, install Django if it is not already available
with `python -m pip install Django`, then run:

```powershell
if (Test-Path db.sqlite3) { Copy-Item db.sqlite3 "$env:TEMP\chat-app-db-backup.sqlite3" }
python manage.py migrate
python manage.py runserver
```

The migration preserves existing room messages, including long legacy message
text. New messages are limited to 2,000 characters.

The local development settings use `DEBUG=True` and a development-only secret
key. For deployment, set `DJANGO_DEBUG=False`, `DJANGO_SECRET_KEY` to a
private random key, and `DJANGO_ALLOWED_HOSTS` to a comma-separated list of
hostnames. Serve production traffic over HTTPS and configure secure cookies,
HTTPS redirects, and HSTS in accordance with your hosting setup before
deployment.

Run the chat app tests with:

```powershell
python manage.py test chat
```