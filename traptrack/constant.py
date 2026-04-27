from enum import Enum
import os
import re

# define the constant for the result page template
RESULT_GENERIC_PAGE = "result_generic.html"

# define the directory for uploaded images (relative to this file)
UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "static", "uploads")

# define allowed image extensions for profile pictures
ALLOWED_IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}

# define regex patterns for validating usernames and emails
USERNAME_RE = re.compile(r"^[A-Za-z0-9_]{3,50}$")

# define a regex pattern for validating email addresses (simple version)
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


# Define the event types as an enumeration

class UserRole(str, Enum):
    ADMIN = "Admin"
    OPERATOR = "Operator"
    OBSERVER = "Observer"


class UserActive(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
