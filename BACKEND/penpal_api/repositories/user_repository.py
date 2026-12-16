"""UserRepository: the users and user_interests tables."""

PROFILE_COLUMNS = "username, age, gender, location, social_media_link AS social_link, gmail AS email, avatar"

# Profile fields that can be updated, and the column each one is stored in.
UPDATABLE_COLUMNS = {
    "email": "gmail",
    "social_link": "social_media_link",
    "avatar": "avatar",
    "password_hash": "password",
}


class UserRepository:
    def __init__(self, db):
        self.db = db

    # Reading ----------------------------------------------------------------

    def exists(self, username):
        return self.db.fetch_one("SELECT 1 FROM users WHERE LOWER(username) = LOWER(%s)", (username,)) is not None

    def find_credentials(self, username):
        """{'id', 'username', 'password_hash'} or None."""
        return self.db.fetch_one(
            "SELECT id, username, password AS password_hash FROM users WHERE username = %s", (username,))

    def find_profile(self, username):
        profile = self.db.fetch_one(f"SELECT {PROFILE_COLUMNS} FROM users WHERE username = %s", (username,))
        if profile is not None:
            profile["interests"] = self.interests_of(username)
        return profile

    def interests_of(self, username):
        return self.db.fetch_column(
            "SELECT interest FROM user_interests WHERE username = %s ORDER BY id", (username,))

    def location_of(self, username):
        row = self.db.fetch_one("SELECT location FROM users WHERE username = %s", (username,))
        return row["location"] if row else None

    def find_suggestion(self, username, exclude):
        """First user who is not `username`, not in `exclude`, and has no
        pending or accepted friend request with `username` either way."""
        skipped = [username, *exclude]
        placeholders = ", ".join(["%s"] * len(skipped))
        return self.db.fetch_one(
            f"""
            SELECT username, age, gender, location
            FROM users
            WHERE username NOT IN ({placeholders})
              AND username NOT IN (
                  SELECT to_user FROM friend_requests
                  WHERE from_user = %s AND status IN ('pending', 'accepted')
                  UNION
                  SELECT from_user FROM friend_requests
                  WHERE to_user = %s AND status IN ('pending', 'accepted'))
            ORDER BY id
            LIMIT 1
            """,
            (*skipped, username, username),
        )

    # Writing ----------------------------------------------------------------

    def create(self, user, interests):
        """Insert a user and their interests. `user` holds the column values."""
        with self.db.transaction():
            self.db.execute(
                "INSERT INTO users (username, age, location, gender, password, social_media_link, gmail) "
                "VALUES (%(username)s, %(age)s, %(location)s, %(gender)s, %(password_hash)s, "
                "%(social_link)s, %(email)s)",
                user,
            )
            self.db.execute_many(
                "INSERT INTO user_interests (username, interest) VALUES (%s, %s)",
                [(user["username"], interest) for interest in interests],
            )

    def update(self, username, changes):
        """Update some of UPDATABLE_COLUMNS; returns False if the user doesn't exist."""
        assignments = ", ".join(f"{UPDATABLE_COLUMNS[key]} = %s" for key in changes)
        with self.db.transaction():
            if self.db.fetch_one("SELECT 1 FROM users WHERE username = %s", (username,)) is None:
                return False
            self.db.execute(f"UPDATE users SET {assignments} WHERE username = %s",
                            (*changes.values(), username))
        return True

    def delete(self, username):
        """Delete a user. Their friendships and friend requests go with them
        (ON DELETE CASCADE). Returns False if the user didn't exist."""
        with self.db.transaction():
            self.db.execute("DELETE FROM user_interests WHERE username = %s", (username,))
            deleted, _ = self.db.execute("DELETE FROM users WHERE username = %s", (username,))
        return deleted > 0
