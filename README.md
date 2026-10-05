# eKYC — Identity Verification with OCR & Face Recognition

A Streamlit-based eKYC prototype that combines **document image processing, OCR, face detection, face verification, and MySQL-backed duplicate detection** into one registration workflow.

> Portfolio note: this repository is a cleaned and reorganized portfolio copy of the referenced eKYC project. Real/sample identity documents, personal face images, generated logs, secrets, and machine-specific environment files are intentionally excluded.

## What the system does

1. Upload a PAN-card image and a face/selfie image.
2. Detect and crop the ID-card region with OpenCV preprocessing.
3. Detect the largest face on the ID card using Haar Cascade.
4. Compare the ID-card face against the uploaded face with DeepFace.
5. Extract PAN text using EasyOCR.
6. Parse key fields such as PAN number, name, father's name, and DOB.
7. Check MySQL for duplicate registrations.
8. Store a new record and its face embedding when the user is not already registered.

## Architecture

```text
PAN Image ──► Image Preprocessing ──► ID Card ROI ──► OCR ──► Post-processing ──► Structured data ──► MySQL
                         │                                  
                         └────────► Face Detection ──► Face Verification ◄── Selfie Image
                                                        │
                                                        └──► Duplicate Check ──► Register / Reject
```

See `docs/architecture.drawio` for the application flow and `docs/ocr-flow.drawio` for the OCR/face-processing flow.

## Tech stack

**Python, Streamlit, OpenCV, EasyOCR, DeepFace, face-recognition, NumPy, Pandas, PyYAML, MySQL, SQLAlchemy**

## Repository structure

```text
eKYC/
├── app.py
├── config.yaml
├── schema.sql
├── .env.example
├── .gitignore
├── requirements.txt
├── requirements_deepface.txt
├── README.md
├── docs/
│   ├── architecture.drawio
│   └── ocr-flow.drawio
├── src/
│   └── README.md
├── data/
│   ├── 01_raw_data/
│   │   └── README.md
│   ├── 02_intermediate_data/
│   │   └── README.md
│   └── models/
│       └── README.md
└── notebooks/
    └── README.md
```

## Setup

### 1. Clone and create an environment

```bash
git clone <your-repository-url>
cd eKYC
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
pip install -r requirements_deepface.txt
```

`dlib`/`face-recognition` and DeepFace/TensorFlow can be platform-sensitive. Install the compatible builds for your Python/OS if the pinned environment does not install cleanly.

### 3. Configure MySQL

Create the database/table:

```bash
mysql -u root -p < schema.sql
```

Set the environment variables from `.env.example` before starting the app. Do **not** commit real passwords or `.streamlit/secrets.toml`.

### 4. Add the Haar Cascade model

Place OpenCV's `haarcascade_frontalface_default.xml` at:

```text
data/models/haarcascade_frontalface_default.xml
```

The source project used this model locally. This portfolio package intentionally does not bundle unrelated personal/sample data.

### 5. Run

```bash
streamlit run app.py
```

Open the local Streamlit URL shown in the terminal.

## Expected database schema

The provided `schema.sql` creates:

- `id`: document identifier / primary key
- `name`: extracted name
- `father_name`: extracted father's name
- `dob`: date of birth
- `id_type`: document type
- `embedding`: serialized face embedding

## Design decisions

### Image preprocessing
The pipeline converts the image to grayscale, applies Gaussian blur to reduce high-frequency noise, performs adaptive thresholding, finds external contours, and selects the largest contour as the likely document region.

### Face verification
A Haar Cascade detector extracts the largest face from the document ROI. DeepFace then compares that face against the uploaded face image. The workflow stops when verification fails.

### OCR and post-processing
EasyOCR performs text recognition with a configurable confidence threshold. The post-processing stage maps OCR tokens to PAN-specific fields and attempts to parse dates in `DD/MM/YYYY` format.

### Duplicate prevention
The document ID is used as the primary lookup key. Existing records are displayed rather than inserted again.

## Security and privacy

This is a **prototype / academic portfolio project**, not a production KYC system. Production deployment would require stronger identity validation, document authenticity checks, encryption, access control, auditability, secure secret management, retention/deletion policies, rate limiting, model evaluation, and compliance with applicable regulations.

Do not upload real Aadhaar/PAN documents or real biometric data to a public repository.

## Known limitations

- The current parser is designed around PAN-card OCR patterns rather than generic identity documents.
- Largest-contour and largest-face heuristics can fail on cluttered images.
- OCR errors can propagate into extracted fields.
- Face verification quality depends on image quality, pose, lighting, and model behavior.
- Database connectivity must be configured locally.
- The application currently focuses on PAN registration rather than a full multi-document KYC platform.

## Original reference

The portfolio copy is based on the publicly available repository:
https://github.com/rauthbibek/eKYC

