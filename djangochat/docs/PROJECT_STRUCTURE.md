Project structure

djangochat/manage.py — Django command-line entry point.
djangochat/djangochat/settings.py — Project configuration, middleware, installed apps, templates, and SQLite settings.
djangochat/djangochat/urls.py — Mounts the chat app’s URLs and Django admin.
djangochat/chat/models.py — Defines rooms, private conversations, and messages.
djangochat/chat/views.py — Handles pages, authentication flows, chat operations, and JSON message endpoints.
djangochat/chat/forms.py — Validates registration, login, room, conversation, and message input.
djangochat/chat/urls.py — Maps chat-related routes to views.
djangochat/chat/tests.py — Django tests for views and chat behavior.
djangochat/chat/migrations/ — Database schema migrations.
djangochat/templates/ — HTML templates: home.html, login.html, register.html, and room.html.
djangochat/db.sqlite3 — The configured local SQLite database. It was inspected only as a project file; its contents were not examined or changed.
The page styles and chat JavaScript are embedded in the HTML templates; there is no separate static-assets folder in the tracked project files.