"""
Speech processing API endpoints using Groq Whisper.
"""
from fastapi import APIRouter, UploadFile, File, HTTPException
from groq import AsyncGroq
from config import get_settings
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["speech"])

@router.post("/transcribe")
async def transcribe_audio(file: UploadFile = File(...)):
    """Transcribes audio using Groq Whisper API (whisper-large-v3)"""
    settings = get_settings()
    
    if not settings.groq_api_key or settings.groq_api_key == "your_groq_api_key_here":
        raise HTTPException(status_code=500, detail="Groq API Key is not configured.")

    client = AsyncGroq(api_key=settings.groq_api_key)
    
    try:
        content = await file.read()
        filename = file.filename or "audio.webm"
        
        response = await client.audio.transcriptions.create(
            file=(filename, content),
            model="whisper-large-v3-turbo",
            response_format="json",
            language="tr",
            temperature=0.0
        )
        
        return {"text": response.text}
        
    except Exception as e:
        logger.error(f"Error transcribing audio: {e}")
        raise HTTPException(status_code=500, detail=f"Transcription error: {str(e)}")
