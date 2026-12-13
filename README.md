# ResuLyZe — AI Resume Matcher

ResuLyZe is a full-stack AI resume analysis application that compares a candidate's resume with a job description. It combines sentence-transformer semantic similarity, domain detection, and keyword-based skill extraction to produce a match score and actionable skill gap analysis.

## Features

- Upload resumes in PDF or DOCX format
- Extract resume text automatically
- Compare resume and job description using a local Sentence-BERT model
- Identify matched and missing skills
- Detect resume and job domains
- Display a match label: **GOOD**, **PARTIAL**, or **POOR**
- Provide a modern Streamlit web interface
- Expose the matching engine through a FastAPI endpoint

## Technology Stack

- **Frontend:** Streamlit
- **Backend:** FastAPI, Pydantic
- **Machine Learning:** Sentence Transformers
- **Embedding Model:** Bundled local MiniLM model
- **Document Parsing:** pdfplumber, python-docx

## Project Structure

```text
resume matcher/
├── backend/
│   ├── main.py          # FastAPI application and matching logic
│   └── test.py          # Model loading smoke test
├── frontend/
│   └── app.py           # Streamlit interface
├── model/               # Local Sentence-BERT model files
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.10 or newer
- Pip
- Internet access may be required during initial package installation

## Installation

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Running the Application

Open two terminals in the project root directory.

### 1. Start the API

```powershell
uvicorn backend.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

Interactive API documentation:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

### 2. Start the Streamlit UI

```powershell
streamlit run frontend/app.py
```

Open the local URL shown in the terminal, usually `http://localhost:8501`.

## API Usage

### Health Check

```http
GET /
```

### Match Resume to Job

```http
POST /match
Content-Type: application/json
```

Request body:

```json
{
  "resume": "Python developer with machine learning and pandas experience",
  "job": "Looking for a Python developer with NLP and scikit-learn skills"
}
```

Example response:

```json
{
  "score": 0.72,
  "label": "GOOD",
  "resume_domain": "Artificial Intelligence",
  "job_domain": "Artificial Intelligence",
  "reason": "Strong domain alignment",
  "matched_skills": ["python", "machine learning"],
  "missing_skills": ["nlp", "scikit-learn"]
}
```

> Scores and extracted skills are heuristic estimates intended for screening assistance, not final hiring decisions.

## How It Works

1. The resume is uploaded and converted to plain text.
2. The Sentence-BERT model creates embeddings for the resume and job description.
3. Cosine similarity calculates a semantic match score.
4. The application detects broad domains and extracts known skills.
5. Matched and missing skills are returned along with a final match label.

## Model Loading Test

```powershell
python backend/test.py
```

This should confirm that the bundled model loads successfully.

## Limitations

- Results depend on resume formatting and text extraction quality.
- The skill database is rule-based and may miss uncommon or emerging technologies.
- Domain detection is a lightweight heuristic rather than a trained classifier.
- The backend stores no candidate data or hiring records.

## Contributing

Contributions are welcome. Fork the repository, create a branch, make your changes, and open a pull request.

## License

Add a license file before publishing if you want to specify permissions for reuse and distribution.
