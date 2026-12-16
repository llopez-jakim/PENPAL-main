"""UserCard: shows a suggested user and what you have in common."""
from app import dialogs

from .highlight_label import HighlightLabel


class UserCard:
    def __init__(self, name, age, gender, location, summary, interest_labels,
                 mutual_label, mutual_button):
        self.name = name
        self.age = age
        self.gender = gender
        self.location = HighlightLabel(location)
        self.summary = summary
        self.interests = [HighlightLabel(label) for label in interest_labels]
        self.mutual_label = mutual_label
        self.mutual_button = mutual_button
        self.user = None
        mutual_button.clicked.connect(self.show_mutual_friends)
        self.clear()

    def show(self, user):
        self.user = user
        self.name.setText(user["username"])
        self.age.setText(f"Age: {user['age']}")
        self.gender.setText(f"Gender: {user['gender'] or '-'}")
        self.location.set_text(f"Location: {user['location'] or '-'}")
        self.location.set_highlighted(user.get("same_location", False))

        interests = user.get("interests", [])
        common = set(user.get("common_interests", []))
        for index, label in enumerate(self.interests):
            label.set_text(interests[index] if index < len(interests) else "")
            label.set_highlighted(label.text() in common)
        count = len(common)
        self.summary.setText(f"Preferences: {count} same interest{'' if count == 1 else 's'}!")

        self._show_mutual_count(user.get("mutual_friends", []))

    def clear(self):
        self.user = None
        for label in (self.name, self.age, self.gender, self.summary):
            label.setText("")
        for label in [self.location, *self.interests]:
            label.set_text("")
            label.set_highlighted(False)
        self._show_mutual_count([])

    def _show_mutual_count(self, mutual_friends):
        count = len(mutual_friends)
        plural = "s" if count > 1 else ""
        self.mutual_label.setText(f"Mutual Friend{plural}: {count}")
        self.mutual_button.setText(f"View Mutual Friend{plural}")
        self.mutual_label.setVisible(count > 0)
        self.mutual_button.setVisible(count > 0)

    def show_mutual_friends(self):
        friends = (self.user or {}).get("mutual_friends", [])
        if friends:
            dialogs.info(self.name, "\n".join(friends), "Mutual Friend" if len(friends) == 1 else "Mutual Friends")
