import uuid
import os
import logging
from fastapi import APIRouter, File, UploadFile, status, FastAPI, HTTPException
from pydantic import BaseModel
import whisper
from transformers import pipeline
from src.models.speeches.exception import SpeechBadRequestException
from src.env import UPLOADS_DIR

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Ensure the uploads folder exists (use absolute path)


router = APIRouter(prefix="/speeches", tags=["speeches"])

# Pydantic model for response
class UserResponse(BaseModel):
    id: str
    transcription: str
    severity: str
    confidence: float

# Load Whisper model (base model for efficiency)
try:
    model = whisper.load_model("base")
except Exception as e:
    raise Exception(f"Failed to load Whisper model: {str(e)}")

# Initialize Hugging Face sentiment analysis pipeline
classifier = pipeline("sentiment-analysis", model="distilbert-base-uncased-finetuned-sst-2-english")

@router.post("/", status_code=status.HTTP_201_CREATED, response_model=UserResponse)
async def transcribe(file: UploadFile = File(...)):
    """Transcribe the speech and return its analysis"""
    try:
        # Validate audio file
        if not file.content_type.startswith("audio/"):
            raise SpeechBadRequestException(msg="Invalid file type. Please upload an audio file (e.g., WAV, MP3).")

        # Get file extension from filename
        file_extension = file.filename.split(".")[-1].lower()
        if file_extension not in ["wav", "mp3"]:
            raise SpeechBadRequestException(msg="Unsupported audio format. Use WAV or MP3.")

        # Read audio file once
        audio_content = await file.read()
        if not audio_content:
            raise SpeechBadRequestException(msg="Empty audio file.")

        # Save audio temporarily in uploads folder with correct extension
        temp_file = os.path.join(UPLOADS_DIR, f"temp_{uuid.uuid4()}.{file_extension}")
        temp_file = os.path.normpath(temp_file)  # Normalize path for Windows
        logger.info(f"Saving temporary file: {temp_file}")
        
        # Write file and ensure handle is closed
        with open(temp_file, "wb") as f:
            f.write(audio_content)
        
        # Verify file exists and is accessible
        if not os.path.exists(temp_file):
            raise SpeechBadRequestException(msg=f"Temporary file not found: {temp_file}")
        logger.info(f"File exists: {temp_file}")

        # Check file permissions
        try:
            with open(temp_file, "rb") as f:
                f.read(1)  # Test read access
        except Exception as e:
            raise SpeechBadRequestException(msg=f"Cannot access file {temp_file}: {str(e)}")

        # Transcribe with Whisper
        try:
            logger.info(f"Transcribing file: {temp_file}")
            result = model.transcribe(temp_file)
            transcription = result["text"].strip()
        except Exception as e:
            raise SpeechBadRequestException(msg=f"Transcription failed: {str(e)}")

        # Clean up temporary file
        try:
            os.remove(temp_file)
            logger.info(f"Deleted temporary file: {temp_file}")
        except Exception as e:
            logger.warning(f"Failed to delete temporary file {temp_file}: {str(e)}")

        if not transcription:
            raise SpeechBadRequestException(msg="No transcription generated.")

        # Analyze transcription for depression
        try:
            result = classifier(transcription)[0]
            severity = (
                "Moderate" if result["label"] == "NEGATIVE" and result["score"] > 0.7
                else "Mild" if result["label"] == "NEGATIVE"
                else "None"
            )
            confidence = result["score"]
        except Exception as e:
            raise SpeechBadRequestException(msg=f"Analysis failed: {str(e)}")

        # Return response with a generated UUID
        return UserResponse(
            id=str(uuid.uuid4()),
            transcription=transcription,
            severity=severity,
            confidence=confidence
        )

    except SpeechBadRequestException as e:
        raise e
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Server error: {str(e)}")
