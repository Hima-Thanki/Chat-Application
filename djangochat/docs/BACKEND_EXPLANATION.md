Backend


Models: Room stores a room name. Conversation stores two user references. Message stores message text, date, sender name, and optional links to a room or conversation.
Relationships: Each message belongs to exactly one room or one private conversation; a database constraint enforces this. Rooms and conversations each expose their messages through the messages relationship. A conversation has two foreign keys to the configured Django user model. Messages also have an optional sender foreign key, which allows the sender relation to be cleared if the account is deleted.
Database constraints: Private conversations cannot contain the same user twice, and the same ordered pair cannot have duplicate conversations. Message indexes support querying by room or conversation and date.
Forms: forms.py validates input, including a 2,000-character message limit and positive room or conversation IDs. Registration and login use Django authentication facilities.
Views: views.py renders the pages, creates or reuses conversations and rooms, accepts messages, and returns JSON for message polling. For example, send_direct_message obtains the sender from the signed-in account rather than trusting a submitted username.
URLs: chat/urls.py routes pages and endpoints such as /send/, /getMessages/<room>/, and /conversations/<id>/messages/. The project-level URL file includes these routes at the site root.