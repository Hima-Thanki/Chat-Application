Security
Authentication: Django’s authentication and session middleware manage signed-in users. The page views for private conversations require login, and the JSON endpoints return an authentication error when a user is not signed in.
CSRF: CsrfViewMiddleware is enabled in settings.py. The HTML forms include Django’s {% csrf_token %} token, including the chat form used for JavaScript POST requests.
Private conversation checks: The private chat page, message retrieval, and message sending all use _get_user_conversation, which looks up a conversation only if the current user is one of its participants. A non-participant gets a not-found response.
Output handling: Chat messages are inserted as text in the browser, which avoids treating message content as HTML.
Development configuration: The settings default to DEBUG=True and a development-only secret key. The README describes environment variables and deployment security settings that should be configured before production use.