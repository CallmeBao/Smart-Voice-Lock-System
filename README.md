
# Smart Voice Lock System
Secure biometric authentication system using speaker recognition.

This project implements a full-stack solution for voice-based access control. It leverages the ECAPA-TDNN deep learning architecture to extract unique vocal features and perform identity verification with high precision.

---

## Key Features
* Biometric Verification: Utilizes the state-of-the-art ECAPA-TDNN model for robust speaker embedding extraction.
* Real-time Performance: Provides low-latency processing with verification results returned in less than 0.5 seconds.
* Data Privacy: Stores 192-dimensional embeddings as binary blobs in SQLite rather than raw audio for sensitive identification.
* Containerized Deployment: Orchestrated with Docker Compose for consistent behavior across different environments.
* Modern Web Interface: React-based frontend using the MediaRecorder API for high-quality 16kHz audio capture.

---

## Technical Stack

### Backend
* Language: Python 3.9
* Framework: FastAPI
* AI Libraries: PyTorch, Torchaudio, SpeechBrain
* Database: SQLite
* Audio Engine: FFmpeg and Pydub

### Frontend
* Framework: React with Vite
* Styling: TailwindCSS
* Communication: Axios

---

## Installation and Setup

### Deployment via Docker
Requirement: Docker Desktop must be installed and running.

1. Open a terminal in the project root directory:
   ```bash
   docker-compose up --build -d
   ```
2. The system will download the pre-trained AI model during the first initialization.
3. Access the services at the following addresses:

         Web Interface: http://localhost:3000

         API Documentation: http://localhost:8000/docs
