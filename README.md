# Chat Application Using Django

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

