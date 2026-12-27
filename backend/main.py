
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import shutil
import uuid
from backend.mask import create_mask_video
app = FastAPI(title="AI Video Restoration API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

MAX_FILE_SIZE = 500 * 1024 * 1024

@app.get("/")
def home():
    return {
        "status": "online",
        "service": "AI Video Restoration",
        "model": "DiffuEraser",
        "model_ready": False
    }
@app.post("/mask/{filename}")
def generate_mask(
    filename: str,
    x: float,
    y: float,
    width: float,
    height: float
):
    if any(v < 0 or v > 1 for v in (x, y, width, height)):
        raise HTTPException(400, "Invalid coordinates")

    if width <= 0 or height <= 0 or x + width > 1 or y + height > 1:
        raise HTTPException(400, "Invalid mask area")

    source = (UPLOAD_DIR / filename).resolve()

    if source.parent != UPLOAD_DIR.resolve() or not source.is_file():
        raise HTTPException(404, "Video not found")

    mask_name = f"{source.stem}_mask.mp4"
    mask_path = UPLOAD_DIR / mask_name

    try:
        metadata = create_mask_video(
            str(source), str(mask_path),
            x, y, width, height
        )
    except Exception as exc:
        raise HTTPException(500, str(exc))

    return {
        "status": "mask_created",
        "mask_filename": mask_name,
        "metadata": metadata
    }
@app.post("/upload")
async def upload_video(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(400, "Missing filename")

    extension = Path(file.filename).suffix.lower()
    if extension not in {".mp4", ".mov", ".avi", ".mkv", ".webm"}:
        raise HTTPException(400, "Unsupported video format")

    filename = f"{uuid.uuid4().hex}{extension}"
    destination = UPLOAD_DIR / filename
    size = 0

    try:
        with destination.open("wb") as output:
            while chunk := await file.read(1024 * 1024):
                size += len(chunk)
                if size > MAX_FILE_SIZE:
                    raise HTTPException(413, "Video is too large")
                output.write(chunk)
    except Exception:
        destination.unlink(missing_ok=True)
        raise
    finally:
        await file.close()

    return {
        "status": "uploaded",
        "filename": filename,
        "size_bytes": size,
        "message": "Video received. AI processing is not connected yet."
    }
