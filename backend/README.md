# AI Thumbnail Generator — Backend API

A production-ready FastAPI backend for generating YouTube thumbnails using **Gemini 3.1 Flash Image Preview**.

---

## Features

| Feature | Endpoint | Description |
|---|---|---|
| Text → Thumbnail | `POST /api/v1/generate` | Describe your thumbnail, get 4 variations |
| YouTube Inspiration | `POST /api/v1/inspiration/youtube` | Paste a YouTube URL, mimic that creator's style |
| Image Inspiration | `POST /api/v1/inspiration/image` | Upload a reference thumbnail, get inspired variations |
| Regenerate | `POST /api/v1/regenerate` | Respin previous generations with subtle/medium/strong variation |
| Edit with Words | `POST /api/v1/edit` | "make text bigger", "add red background" → done |
| History | `GET /api/v1/history` | Paginated history of all generations |

---

## Project Structure

```
thumbnail-generator/
├── main.py                          # FastAPI app entrypoint
├── requirements.txt
├── .env.example
├── temp_images/                     # Generated thumbnails (auto-created)
└── app/
    ├── core/
    │   ├── config.py                # Pydantic settings (reads .env)
    │   └── constants.py             # Enums: Niche, Tone, Mode, etc.
    ├── db/
    │   ├── mongo.py                 # Motor async MongoDB connection
    │   └── repository.py            # CRUD operations for thumbnails
    ├── models/
    │   └── thumbnail.py             # Pydantic request/response models
    ├── routes/
    │   ├── generate.py              # POST /generate
    │   ├── inspiration.py           # POST /inspiration/youtube + /image
    │   ├── regenerate.py            # POST /regenerate
    │   ├── edit.py                  # POST /edit
    │   └── history.py               # GET /history
    ├── services/
    │   ├── prompt_builder.py        # ⭐ Core prompt engineering layer
    │   ├── gemini_service.py        # Gemini streaming API wrapper
    │   └── youtube_service.py       # YouTube URL analysis via yt-dlp
    └── utils/
        ├── image_utils.py           # Upload validation
        └── response_helpers.py      # Response formatting
```

---

## Setup

### 1. Clone and install

```bash
git clone <repo>
cd thumbnail-generator
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

### 3. Start MongoDB

```bash
# Docker (easiest)
docker run -d -p 27017:27017 --name mongo mongo:7

# Or use MongoDB Atlas — update MONGODB_URL in .env
```

### 4. Run the server

```bash
uvicorn main:app --reload --port 8000
```

API docs available at: **http://localhost:8000/docs**

---

## API Usage

### Generate from text

```bash
curl -X POST http://localhost:8000/api/v1/generate \
  -H "Content-Type: application/json" \
  -d '{
    "idea": "I tested every AI tool so you dont have to",
    "topic": "AI productivity",
    "niche": "tech",
    "tone": "clickbait",
    "audience": "developers",
    "include_face": true,
    "include_text": true,
    "thumbnail_text": "AI TOOLS TIER LIST",
    "num_images": 4
  }'
```

### YouTube inspiration

```bash
curl -X POST http://localhost:8000/api/v1/inspiration/youtube \
  -H "Content-Type: application/json" \
  -d '{
    "youtube_url": "https://www.youtube.com/@mkbhd",
    "idea": "Best phones of 2025",
    "niche": "tech",
    "tone": "serious",
    "num_images": 4
  }'
```

### Image inspiration

```bash
curl -X POST http://localhost:8000/api/v1/inspiration/image \
  -F "idea=How I make $10k/month with AI" \
  -F "num_images=4" \
  -F "file=@/path/to/reference_thumbnail.jpg"
```

### Edit with words

```bash
curl -X POST http://localhost:8000/api/v1/edit \
  -H "Content-Type: application/json" \
  -d '{
    "previous_prompt": "<prompt returned from previous /generate call>",
    "edit_instruction": "make the background dark red and text bigger",
    "num_images": 4
  }'
```

### Regenerate variations

```bash
curl -X POST http://localhost:8000/api/v1/regenerate \
  -H "Content-Type: application/json" \
  -d '{
    "previous_prompt": "<prompt returned from previous call>",
    "variation_strength": "strong",
    "num_images": 4
  }'
```

---

## Available Enums

### Niche
`tech` · `finance` · `travel` · `fitness` · `gaming` · `cooking` · `education` · `entertainment` · `business` · `lifestyle`

### Tone
`clickbait` · `serious` · `funny` · `educational` · `motivational` · `shocking`

### Variation Strength (for /regenerate)
`subtle` · `medium` · `strong`

---

## Accessing Generated Thumbnails

Generated thumbnails are served as static files:
```
http://localhost:8000/thumbnails/<filename>
```

The `url` field in API responses contains the direct path, e.g.:
```json
{
  "images": [
    { "index": 0, "url": "/thumbnails/thumbnail_abc123.jpg", "filename": "thumbnail_abc123.jpg" }
  ]
}
```

---

## Notes

- Max **4 thumbnails** per request — hardcoded limit
- No authentication, no credits, no rate limiting (add as needed)
- `yt-dlp` is optional — YouTube inspiration falls back to URL parsing if unavailable
- Images are stored in `temp_images/` — add a cleanup cron job for production
- The `prompt_used` field in responses should be stored client-side to enable `/edit` and `/regenerate`
