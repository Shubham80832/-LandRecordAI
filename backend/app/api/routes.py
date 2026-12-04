import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import get_db
from app.models import Document, Record
from app.pipeline.run import process_document

router = APIRouter(prefix="/api")
ALLOWED_EXT = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp"}


class ReviewIn(BaseModel):
    fields: dict[str, str | None]


def document_to_dict(doc: Document) -> dict:
    return {
        "id": doc.id,
        "filename": doc.filename,
        "status": doc.status,
        "error": doc.error,
        "created_at": doc.created_at.isoformat(),
    }


def record_to_dict(rec: Record) -> dict:
    return {
        "id": rec.id,
        "document_id": rec.document_id,
        "status": rec.status,
        "fields": rec.fields,
        "raw_text": rec.raw_text,
        "created_at": rec.created_at.isoformat(),
    }


@router.post("/documents")
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    ext = Path(file.filename or "").suffix.lower()
    if ext not in ALLOWED_EXT:
        raise HTTPException(400, f"Sirf image files allowed hain: {', '.join(sorted(ALLOWED_EXT))}")

    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    stored = upload_dir / f"{uuid.uuid4().hex}{ext}"
    stored.write_bytes(await file.read())

    doc = Document(filename=file.filename, stored_path=str(stored), status="uploaded")
    db.add(doc)
    db.commit()
    db.refresh(doc)

    record = None
    try:
        result = process_document(str(stored), settings.auto_accept_threshold)
        record = Record(
            document_id=doc.id,
            raw_text=result["raw_text"],
            fields=result["fields"],
            status=result["status"],
        )
        db.add(record)
        doc.status = "processed"
    except Exception as exc:
        doc.status = "failed"
        doc.error = str(exc)
    db.commit()
    db.refresh(doc)
    if record is not None:
        db.refresh(record)

    return {
        "document": document_to_dict(doc),
        "record": record_to_dict(record) if record is not None else None,
    }


@router.get("/documents")
def list_documents(db: Session = Depends(get_db)):
    docs = db.scalars(select(Document).order_by(Document.id.desc())).all()
    return [document_to_dict(d) for d in docs]


@router.get("/records")
def list_records(status: str | None = None, db: Session = Depends(get_db)):
    query = select(Record).order_by(Record.id.desc())
    if status and status != "all":
        query = query.where(Record.status == status)
    return [record_to_dict(r) for r in db.scalars(query).all()]


@router.put("/records/{record_id}/review")
def review_record(record_id: int, payload: ReviewIn, db: Session = Depends(get_db)):
    rec = db.get(Record, record_id)
    if rec is None:
        raise HTTPException(404, "Record nahi mila")

    fields = {name: dict(value) for name, value in rec.fields.items()}
    for name, value in payload.fields.items():
        if name in fields:
            fields[name] = {"value": value, "confidence": 1.0}
    rec.fields = fields          # reassign karna zaroori hai, JSON change detect ke liye
    rec.status = "approved"
    db.commit()
    db.refresh(rec)
    return record_to_dict(rec)


@router.get("/stats")
def stats(db: Session = Depends(get_db)):
    total = db.scalar(select(func.count(Document.id))) or 0
    failed = db.scalar(select(func.count(Document.id)).where(Document.status == "failed")) or 0
    rows = db.execute(select(Record.status, func.count(Record.id)).group_by(Record.status)).all()
    counts = {status: count for status, count in rows}
    return {
        "documents": total,
        "failed": failed,
        "auto_accept": counts.get("auto_accept", 0),
        "review": counts.get("review", 0),
        "approved": counts.get("approved", 0),
    }
