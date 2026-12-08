# Chat App Using Django

A browser-based chat application built with Django. Signed-in users can join or create public group rooms and start private one-to-one conversations with other registered users. Messages are stored in the database and updated in the browser through periodic HTTP polling.

## Technologies

- **Python and Django** — application logic, authentication, forms, templates, URLs, and database access.
- **SQLite** — configured database engine.
- **HTML and CSS** — page structure and styling, with styles embedded in the templates.
- **JavaScript** — sends messages and polls for updates from `room.html`.

The project does not use a separate JavaScript or CSS framework, and it does not implement WebSockets.

## Features

- Email and password account registration and sign-in. Email addresses are not verified.
- Private one-to-one conversations between registered accounts.
- Public group rooms available to signed-in users.
- Message polling with an initial history limited to the latest 50 messages and incremental responses limited to 100 messages.
- Message input is limited to 2,000 characters.

Email verification, phone-number verification, media sharing, read receipts, and push notifications are not implemented.

## Project structure

```text
.
├── README.md
└── djangochat/
    ├── manage.py                 # Django command-line entry point
    ├── db.sqlite3                # Local SQLite database, if present
    ├── chat/
    │   ├── models.py             # Room, Conversation, and Message models
    │   ├── views.py              # Page views and message endpoints
    │   ├── forms.py              # Input validation
    │   ├── urls.py               # Chat application routes
    │   ├── tests.py              # Django tests
    │   └── migrations/           # Database schema migrations
    ├── djangochat/
    │   ├── settings.py           # Project and database configuration
    │   └── urls.py               # Project-level routes
    ├── templates/                # HTML templates, including chat JavaScript and CSS
    └── docs/                     # Detailed project documentation
```

## Detailed documentation

- [Project overview](djangochat/docs/PROJECT_OVERVIEW.md)
- [Project structure](djangochat/docs/PROJECT_STRUCTURE.md)
- [Technologies](djangochat/docs/TECHNOLOGIES.md)
- [Application workflow](djangochat/docs/APPLICATION_WORKFLOW.md)
- [Backend explanation](djangochat/docs/BACKEND_EXPLANATION.md)
- [Frontend explanation](djangochat/docs/FRONTEND_EXPLANATION.md)
- [Message handling and polling](djangochat/docs/MESSAGE_HANDLING.md)
- [Security](djangochat/docs/SECURITY.md)
- [Testing](djangochat/docs/TESTING.md)

## Installation and setup

The commands below are PowerShell commands. Run them from the repository root to enter the Django project directory:

```powershell
Set-Location djangochat
```

There is currently no dependency manifest (such as `requirements.txt`) or declared supported Python/Django version. If Django is not installed in the Python environment you intend to use, install it with:

```powershell
python -m pip install Django
```

The application uses SQLite, configured in `djangochat/settings.py` as `db.sqlite3` in the current project directory. Before applying migrations to an existing database, make a backup from the `djangochat` directory:

```powershell
if (Test-Path .\db.sqlite3) {
    Copy-Item .\db.sqlite3 "$env:TEMP\chat-app-db-backup-$(Get-Date -Format 'yyyyMMdd-HHmmss').sqlite3"
}
```

The migration history changes the message room field from legacy text to a relationship with a room record. The checked migrations do not contain an explicit data migration for that conversion, so do not assume an existing database will be preserved as intended: verify the migration against a backup of your database before upgrading it. For a new or empty database, apply the migrations with:

```powershell
python manage.py migrate
```

## Configuration and running locally

From the `djangochat` directory, start Django's development server:

```powershell
python manage.py runserver
```

The local settings default to `DEBUG=True`, a development-only secret key, and `localhost`, `127.0.0.1`, and `testserver` as allowed hosts. These are development settings, not production-ready settings.

For deployment, set `DJANGO_DEBUG=False`, provide `DJANGO_SECRET_KEY` as a private random key, and set `DJANGO_ALLOWED_HOSTS` to a comma-separated list of the hostnames serving the application. Do not commit the production secret key. The current settings do not enable secure cookies, HTTPS redirects, or HSTS; configure these separately for the hosting environment before serving production traffic over HTTPS.

## Tests

Tests are defined in `djangochat/chat/tests.py`. From the `djangochat` directory, run:

```powershell
python manage.py test chat
```

The tests cover account flows, private conversation access, message sending, and selected polling behavior. This README update does not report a test run or test result.
