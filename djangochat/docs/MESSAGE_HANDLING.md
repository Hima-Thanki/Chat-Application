Message updates

The application uses HTTP polling, not WebSockets. The JavaScript requests messages immediately and then schedules another request about every 1.5 seconds. It sends an after_id cursor to request newer messages after the initial load.

The initial response is limited to the most recent 50 messages; incremental responses are limited to 100. This is a straightforward approach that works with the existing HTTP views, but it checks periodically rather than delivering updates instantly. The source does not implement WebSocket connections.