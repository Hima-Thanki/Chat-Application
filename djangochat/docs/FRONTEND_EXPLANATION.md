Frontend

The dashboard and account pages are rendered with Django templates. In room.html, the form contains either a room_id or conversation_id and a message field. The JavaScript serializes the form and sends it to the appropriate endpoint with fetch.

The browser retrieves JSON messages and creates message elements using DOM APIs. It uses textContent for message text and sender names, rather than inserting those values as HTML. Messages are styled as incoming or outgoing based on the current username, and the display scrolls to the latest message.