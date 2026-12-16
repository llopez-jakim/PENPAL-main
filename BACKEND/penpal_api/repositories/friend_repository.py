"""FriendRepository: the friend_requests and friendships tables."""

REQUEST_COLUMNS = "id, from_user, to_user, status"


class FriendRepository:
    def __init__(self, db):
        self.db = db

    # Friendships ------------------------------------------------------------

    def friends_of(self, username):
        return set(self.db.fetch_column(
            "SELECT user2 FROM friendships WHERE user1 = %s "
            "UNION SELECT user1 FROM friendships WHERE user2 = %s",
            (username, username),
        ))

    # Friend requests --------------------------------------------------------

    def find_request(self, request_id):
        return self.db.fetch_one(f"SELECT {REQUEST_COLUMNS} FROM friend_requests WHERE id = %s", (request_id,))

    def has_open_request(self, user_a, user_b):
        """True if a pending or accepted request exists between the two, either way."""
        return self.db.fetch_one(
            "SELECT 1 FROM friend_requests WHERE status IN ('pending', 'accepted') AND "
            "((from_user = %s AND to_user = %s) OR (from_user = %s AND to_user = %s))",
            (user_a, user_b, user_b, user_a),
        ) is not None

    def incoming(self, username, status="pending"):
        return self.db.fetch_all(
            f"SELECT {REQUEST_COLUMNS} FROM friend_requests WHERE to_user = %s AND status = %s ORDER BY id",
            (username, status),
        )

    def outgoing(self, username):
        return self.db.fetch_all(
            f"SELECT {REQUEST_COLUMNS} FROM friend_requests WHERE from_user = %s ORDER BY id",
            (username,),
        )

    def create_request(self, from_user, to_user):
        _, request_id = self.db.execute(
            "INSERT INTO friend_requests (from_user, to_user, status) VALUES (%s, %s, 'pending')",
            (from_user, to_user),
        )
        return self.find_request(request_id)

    def accept(self, request):
        """Mark the request accepted and record the friendship."""
        with self.db.transaction():
            self.db.execute("UPDATE friend_requests SET status = 'accepted' WHERE id = %s", (request["id"],))
            self.db.execute("INSERT IGNORE INTO friendships (user1, user2) VALUES (%s, %s)",
                            (request["to_user"], request["from_user"]))

    def reject(self, request):
        self.db.execute("UPDATE friend_requests SET status = 'rejected' WHERE id = %s", (request["id"],))
