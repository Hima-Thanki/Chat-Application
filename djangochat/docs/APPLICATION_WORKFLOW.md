Application workflow

Registration: A visitor submits an email and password on register.html. RegistrationForm lowercases the email, checks for an existing account, and uses Django’s user-creation form. On success, the view signs the new user in and redirects to the dashboard.
Login: The login form accepts an email and password. EmailLoginForm authenticates against the email stored as the user’s username; successful login redirects to the dashboard.
Dashboard: Signed-in users see their private conversations and public rooms on home.html. They can enter an email to start a private chat or enter a room name to join or create a public room.
Public rooms: The room form posts to checkview. The view gets or creates a room and redirects to its chat page.
Private conversations: The conversation form looks up the other registered user by email. The two users are placed in a consistent order before the conversation is created or reused, then the user is sent to the conversation page.
Chatting: Both public rooms and private conversations use room.html. The template is configured with the relevant message and send URLs, and the JavaScript sends and retrieves messages.
Email addresses are used to find accounts, but the README notes that email ownership is not verified.