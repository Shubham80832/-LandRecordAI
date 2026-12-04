# LandRecord AI

Land record scan (image) upload karo -> OpenCV se preprocessing + text block detection ->
Tesseract OCR (Hindi + English) -> field extraction -> validation/routing ->
human review -> records list aur dashboard.

Database default mein SQLite hai, isliye Docker ki zarurat nahi.
PostgreSQL + PostGIS ke liye `docker-compose.yml` aur `.env` mein DATABASE_URL dekhein.

## Requirements
- Python 3.11
- Node.js LTS
- Tesseract OCR (Windows: UB Mannheim installer, Hindi language data select karein)

## Run
Backend: see START_HERE.txt
