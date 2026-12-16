"""UserService: sign up, profile, profile changes, account deletion."""
from shared.validation import (AVATARS, GENDERS, MIN_AGE, MIN_INTERESTS, is_valid_email,
                               is_valid_social_link, validate_password)

from ..errors import BadRequest, Conflict, NotFound


def _text(data, key):
    value = data.get(key)
    return value.strip() if isinstance(value, str) else ""


class UserService:
    def __init__(self, users, auth):
        self.users = users
        self.auth = auth

    def register(self, data):
        username = _text(data, "username")
        password = data.get("password") or ""
        location = _text(data, "location")
        email = _text(data, "email")
        social_link = _text(data, "social_link") or None
        gender = data.get("gender")
        age = data.get("age")
        interests = data.get("interests") or []

        if not (username and password and location and email and gender):
            raise BadRequest("Missing required fields.")
        if gender not in GENDERS:
            raise BadRequest(f"Gender must be one of: {', '.join(GENDERS)}.")
        if not isinstance(age, int) or age < MIN_AGE:
            raise BadRequest(f"Age must be a number and at least {MIN_AGE}.")
        if not is_valid_email(email):
            raise BadRequest("Please enter a valid email address.")
        if social_link and not is_valid_social_link(social_link):
            raise BadRequest("Invalid social media link.")
        if len(set(interests)) < MIN_INTERESTS:
            raise BadRequest(f"Please select at least {MIN_INTERESTS} interests.")
        password_issue = validate_password(password)
        if password_issue:
            raise BadRequest(password_issue)
        if self.users.exists(username):
            raise Conflict("Username already exists.")

        self.users.create(
            {"username": username, "age": age, "location": location, "gender": gender,
             "password_hash": self.auth.hash_password(password),
             "social_link": social_link, "email": email},
            sorted(set(interests), key=interests.index),
        )
        return self.profile(username)

    def profile(self, username):
        profile = self.users.find_profile(username)
        if profile is None:
            raise NotFound("User not found.")
        return profile

    def update(self, username, data):
        """Change any of: email, social_link, avatar, password."""
        changes = {}
        if "email" in data:
            email = _text(data, "email")
            if not is_valid_email(email):
                raise BadRequest("Please enter a valid email address.")
            changes["email"] = email
        if "social_link" in data:
            social_link = _text(data, "social_link")
            if social_link and not is_valid_social_link(social_link):
                raise BadRequest("Invalid social media link.")
            changes["social_link"] = social_link or None
        if "avatar" in data:
            if data["avatar"] not in AVATARS:
                raise BadRequest("Unknown profile picture.")
            changes["avatar"] = data["avatar"]
        if "password" in data:
            password_issue = validate_password(data.get("password") or "")
            if password_issue:
                raise BadRequest(password_issue)
            changes["password_hash"] = self.auth.hash_password(data["password"])
        if not changes:
            raise BadRequest("Nothing to update.")

        if not self.users.update(username, changes):
            raise NotFound("User not found.")
        return self.profile(username)

    def delete(self, username):
        if not self.users.delete(username):
            raise NotFound("User not found.")
