from fastapi import status, HTTPException

class SpeechBadRequestException(HTTPException):
    def __init__(self, msg = "Invalid Speech data."):
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=msg)