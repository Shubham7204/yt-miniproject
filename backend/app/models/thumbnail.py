from pydantic import BaseModel, HttpUrl, Field, validator
from typing import Optional, List
from app.core.constants import Niche, Tone, VariationStrength, MAX_THUMBNAILS


# ──────────────────────────────────────────────
# Request Models
# ──────────────────────────────────────────────

class GenerateRequest(BaseModel):
    idea: str = Field(..., min_length=3, max_length=500, description="Thumbnail idea or description")
    topic: str = Field(..., description="Main topic of the video")
    niche: Niche = Field(default=Niche.TECH, description="Content niche")
    tone: Tone = Field(default=Tone.CLICKBAIT, description="Thumbnail tone/style")
    audience: str = Field(default="general", description="Target audience")
    include_face: bool = Field(default=True, description="Whether to include a face/person")
    include_text: bool = Field(default=True, description="Whether to include text overlay")
    thumbnail_text: Optional[str] = Field(None, max_length=50, description="Text to show on thumbnail")
    num_images: int = Field(default=4, ge=1, le=MAX_THUMBNAILS, description="Number of variations (max 4)")

    @validator("idea")
    def auto_enhance_vague_idea(cls, v):
        vague_phrases = ["something cool", "make something", "anything", "idk", "random"]
        if any(p in v.lower() for p in vague_phrases):
            return v + " — create an eye-catching, high-energy YouTube thumbnail"
        return v


class YoutubeInspirationRequest(BaseModel):
    youtube_url: str = Field(..., description="YouTube video/channel URL")
    idea: str = Field(..., min_length=3, max_length=500, description="Your thumbnail idea")
    niche: Optional[Niche] = Field(default=None)
    tone: Optional[Tone] = Field(default=Tone.CLICKBAIT)
    num_images: int = Field(default=4, ge=1, le=MAX_THUMBNAILS)


class RegenerateRequest(BaseModel):
    previous_prompt: str = Field(..., description="The prompt used in the previous generation")
    variation_strength: VariationStrength = Field(default=VariationStrength.MEDIUM)
    num_images: int = Field(default=4, ge=1, le=MAX_THUMBNAILS)


class EditRequest(BaseModel):
    previous_prompt: str = Field(..., description="The original generation prompt")
    edit_instruction: str = Field(..., min_length=3, max_length=500, description="What to change")
    num_images: int = Field(default=4, ge=1, le=MAX_THUMBNAILS)


# ──────────────────────────────────────────────
# Response Models
# ──────────────────────────────────────────────

class ThumbnailImage(BaseModel):
    index: int
    url: str
    filename: str


class ThumbnailResponse(BaseModel):
    id: str
    mode: str
    prompt_used: str
    images: List[ThumbnailImage]
    num_generated: int
    metadata: dict


class HistoryResponse(BaseModel):
    total: int
    items: List[dict]
