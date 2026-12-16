"""File locations used by the app."""
import os

from shared.validation import AVATARS

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(ROOT_DIR, 'FRONTEND')
IMAGES_DIR = os.path.join(ROOT_DIR, 'resources', 'images')
AVATARS_DIR = os.path.join(IMAGES_DIR, 'Change_Profile_assets')
DEFAULT_AVATAR = os.path.join(IMAGES_DIR, 'DefaultProfile.png')


def avatar_path(avatar):
    """Image file for a saved avatar name such as 'profile3.png'."""
    if avatar in AVATARS:
        return os.path.join(AVATARS_DIR, avatar)
    return DEFAULT_AVATAR
