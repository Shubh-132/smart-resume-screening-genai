import shutil
import tempfile
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.services.resume_parser import parse_resume, ResumeParsingError
from app.utils.file_utils import UnsupportedFileTypeError, FileTooLargeError, EmptyFileError

router = APIRouter(prefix="/api/resumes", tags=["resumes"])


@router.post("/upload")
def upload_resume(file: UploadFile = File(...)):
    tmp_dir = Path(tempfile.mkdtemp())
    tmp_path = tmp_dir / file.filename

    with tmp_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        parsed = parse_resume(tmp_path)
    except (UnsupportedFileTypeError, EmptyFileError, FileTooLargeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except ResumeParsingError as exc:
        raise HTTPException(status_code=422, detail=str(exc))

    return {
        "filename": parsed.source_filename,
        "name": parsed.contact.name,
        "email": parsed.contact.email,
        "phone": parsed.contact.phone,
        "character_count": parsed.character_count,
        "warnings": parsed.warnings,
    }
