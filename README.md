# YouTube Transcript API

A simple API for fetching YouTube video transcripts using `youtube-transcript-api`.

## Requirements

- Python 3.11+
- If you are using Python 3.14, the dependency is pinned to `youtube-transcript-api==1.2.4` because no `>=1.8.0` version exists on PyPI for this environment.

## Installation

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run the API

```bash
uvicorn app.main:app --reload
```

The interactive docs will be available at `http://127.0.0.1:8000/docs`.

## Docker

Build the image:

```bash
docker build -t youtube-transcript-api .
```

Run locally:

```bash
docker run -p 8000:8000 youtube-transcript-api
```

Railway will automatically use the `Dockerfile` if you deploy this repository as a Docker service. The app listens on `0.0.0.0` and uses the `PORT` environment variable when provided.

## Endpoints

### Get transcript

`GET /transcripts/{video_id}`

Optional query parameters:

- `languages`: comma-separated language codes, for example `en,es`
- `translate_to`: translate the transcript to the requested language
- `preserve_formatting`: `true` to keep HTML tags such as `<i>` and `<b>`
- `output`: `json` (default) or `text`

### Example

```bash
curl "http://127.0.0.1:8000/transcripts/dQw4w9WgXcQ?languages=en,es&output=json"
```
