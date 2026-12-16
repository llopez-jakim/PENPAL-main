"""Reusable UI components.

The screens are drawn by the Qt Designer files in FRONTEND/. A component takes
some of those widgets and gives them behaviour (show a user, pick avatars,
toggle interests, ...), so pages only combine components and call the API.
"""
from .avatar_picker import AvatarPicker
from .confirmed_input import ConfirmedInput
from .highlight_label import HighlightLabel
from .nav_bar import NavBar
from .slot_list import SlotList
from .toggle_group import ToggleGroup
from .user_card import UserCard

__all__ = ["AvatarPicker", "ConfirmedInput", "HighlightLabel", "NavBar", "SlotList", "ToggleGroup", "UserCard"]
