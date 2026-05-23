from typing import Optional, List

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse, PlainTextResponse
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.formatters import TextFormatter
from youtube_transcript_api._errors import (
    TranscriptsDisabled,
    NoTranscriptFound,
    VideoUnavailable,
    CouldNotRetrieveTranscript,
    RequestBlocked,
    IpBlocked,
    YouTubeTranscriptApiException,
)

app = FastAPI(
    title="YouTube Transcript API",
    description="API for retrieving YouTube transcripts using youtube-transcript-api.",
    version="0.1.0",
)


def _parse_languages(languages: Optional[str]) -> List[str]:
    if not languages:
        return ["en"]
    return [language.strip() for language in languages.split(",") if language.strip()]


@app.get("/")
async def root() -> dict:
    return {
        "message": "YouTube Transcript API is running.",
        "usage": "/transcripts/{video_id}?languages=en,es&translate_to=es&preserve_formatting=true&output=json",
    }


@app.get("/transcripts/{video_id}")
async def get_transcript(
    video_id: str,
    languages: Optional[str] = Query(
        None, description="Comma-separated language codes, for example en,es"
    ),
    translate_to: Optional[str] = Query(
        None, description="Language to translate the transcript to"
    ),
    preserve_formatting: bool = Query(
        False, description="Preserve HTML tags such as <i> and <b>"
    ),
    output: str = Query("json", description="Response format: json or text"),
):
    languages_list = _parse_languages(languages)
    try:
        ytt_api = YouTubeTranscriptApi()

        if translate_to:
            transcript_list = ytt_api.list(video_id)
            transcript = transcript_list.find_transcript(languages_list)
            transcript = transcript.translate(translate_to)
            fetched_transcript = transcript.fetch(
                preserve_formatting=preserve_formatting
            )
        else:
            fetched_transcript = ytt_api.fetch(
                video_id,
                languages=languages_list,
                preserve_formatting=preserve_formatting,
            )

    except (
        TranscriptsDisabled,
        NoTranscriptFound,
        VideoUnavailable,
        CouldNotRetrieveTranscript,
        RequestBlocked,
        IpBlocked,
    ) as error:
        raise HTTPException(status_code=404, detail=str(error))
    except YouTubeTranscriptApiException as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))

    transcript_data = [
        {
            "text": snippet["text"],
            "start": snippet["start"],
            "duration": snippet["duration"],
        }
        for snippet in fetched_transcript.to_raw_data()
    ]

    payload = {
        "video_id": fetched_transcript.video_id,
        "language": fetched_transcript.language,
        "language_code": fetched_transcript.language_code,
        "is_generated": fetched_transcript.is_generated,
        "snippets": transcript_data,
    }

    if output.lower() == "text":
        text_result = TextFormatter().format_transcript(fetched_transcript)
        return PlainTextResponse(content=text_result)

    return JSONResponse(content=payload)
