Testing
The existing tests contain 17 Django test methods. They cover:

Dashboard access and filtering out unnamed legacy rooms.
Registration, duplicate-email rejection, case-insensitive login, and invalid login.
Login requirements for private chat routes and JSON message APIs.
Creating and reusing a private conversation, and rejecting a conversation with oneself.
Allowing participants—but not outsiders—to access private chats and send private messages.
Private-message sender identity and initial/incremental message polling.
Public-room message sender identity and rejection of an invalid polling cursor.