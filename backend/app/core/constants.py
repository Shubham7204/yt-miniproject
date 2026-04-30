from enum import Enum


class Niche(str, Enum):
    TECH = "tech"
    FINANCE = "finance"
    TRAVEL = "travel"
    FITNESS = "fitness"
    GAMING = "gaming"
    COOKING = "cooking"
    EDUCATION = "education"
    ENTERTAINMENT = "entertainment"
    BUSINESS = "business"
    LIFESTYLE = "lifestyle"


class Tone(str, Enum):
    CLICKBAIT = "clickbait"
    SERIOUS = "serious"
    FUNNY = "funny"
    EDUCATIONAL = "educational"
    MOTIVATIONAL = "motivational"
    SHOCKING = "shocking"


class ThumbnailMode(str, Enum):
    TEXT = "text"
    INSPIRATION_YOUTUBE = "inspiration_youtube"
    INSPIRATION_IMAGE = "inspiration_image"
    REGENERATE = "regenerate"
    EDIT = "edit"


class VariationStrength(str, Enum):
    SUBTLE = "subtle"
    MEDIUM = "medium"
    STRONG = "strong"


MAX_THUMBNAILS = 4
GEMINI_MODEL = "gemini-3.1-flash-image-preview"
ASPECT_RATIO = "16:9"
IMAGE_SIZE = "1K"