"""RecommendationService: picks the next user to suggest and what you share with them."""
from ..errors import NotFound


class RecommendationService:
    def __init__(self, users, friends):
        self.users = users
        self.friends = friends

    def next_for(self, username, exclude=()):
        suggestion = self.users.find_suggestion(username, list(exclude))
        if suggestion is None:
            raise NotFound("No more users to suggest.")

        other = suggestion["username"]
        interests = self.users.interests_of(other)
        my_location = self.users.location_of(username)
        return {
            **suggestion,
            "interests": interests,
            "common_interests": sorted(set(interests) & set(self.users.interests_of(username))),
            "same_location": bool(suggestion["location"]) and suggestion["location"] == my_location,
            "mutual_friends": sorted(self.friends.friends_of(username) & self.friends.friends_of(other)),
        }
