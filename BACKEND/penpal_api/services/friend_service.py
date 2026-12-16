"""FriendService: friend requests and friend lists."""
from ..errors import BadRequest, Conflict, Forbidden, NotFound

ANSWERS = ("accepted", "rejected")


class FriendService:
    def __init__(self, users, friends):
        self.users = users
        self.friends = friends

    def friends_of(self, username):
        return sorted(self.friends.friends_of(username))

    def requests_of(self, username, direction):
        if direction == "incoming":
            return self.friends.incoming(username)
        if direction == "outgoing":
            return self.friends.outgoing(username)
        raise BadRequest("direction must be 'incoming' or 'outgoing'.")

    def send_request(self, from_user, to_user):
        if not to_user:
            raise BadRequest("to_user is required.")
        if from_user == to_user:
            raise BadRequest("You can't add yourself.")
        if not self.users.exists(to_user):
            raise NotFound("User not found.")
        if self.friends.has_open_request(from_user, to_user):
            raise Conflict("You already have a friend request with this user.")
        return self.friends.create_request(from_user, to_user)

    def answer_request(self, request_id, username, status):
        """Accept or reject a pending request sent to `username`."""
        if status not in ANSWERS:
            raise BadRequest("status must be 'accepted' or 'rejected'.")
        request = self.friends.find_request(request_id)
        if request is None:
            raise NotFound("Friend request not found.")
        if request["to_user"] != username:
            raise Forbidden("Only the person who received this request can answer it.")
        if request["status"] != "pending":
            raise Conflict("This friend request was already answered.")

        if status == "accepted":
            self.friends.accept(request)
        else:
            self.friends.reject(request)
        return self.friends.find_request(request_id)
