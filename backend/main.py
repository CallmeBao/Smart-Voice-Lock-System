import os
import shutil
import time
import logging
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from backend.models_api import VoiceAuthenticator
from backend.database import init_db, save_user_embedding, get_all_user_embeddings
from utils.audio_processor import convert_and_load_audio

# System Logging Setup
logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s')
logger = logging.getLogger("SmartLock_Core")

app = FastAPI(title="SmartLock Voice Auth API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

auth_model = VoiceAuthenticator()
init_db()

OWNER_ID = "smartlock_owner"

@app.get("/", response_class=HTMLResponse)
def serve_frontend():
    with open("frontend/index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.post("/enroll")
async def enroll_voice(file: UploadFile = File(...)):
    temp_path = f"temp_{file.filename}"
    try:
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        signal = convert_and_load_audio(temp_path)
        embedding = auth_model.extract_embedding(signal)
        
        save_user_embedding(OWNER_ID, embedding)
        
        # Đếm số lượng embedding hiện có
        current_embs = len(get_all_user_embeddings(OWNER_ID))
        logger.info(f"Enrollment success. Total samples for {OWNER_ID}: {current_embs}")
        
        return {"status": "success", "message": f"Đã lưu mẫu giọng thứ {current_embs}. Khuyến nghị lưu 3-5 mẫu."}
    finally:
        if os.path.exists(temp_path): os.remove(temp_path)

@app.post("/verify")
async def verify_voice(file: UploadFile = File(...)):
    start_time = time.time()
    owner_embs = get_all_user_embeddings(OWNER_ID)
    
    if not owner_embs:
        logger.warning("Verification failed: No owner enrolled.")
        raise HTTPException(status_code=400, detail="Chưa có giọng chủ khóa. Vui lòng Enroll.")
        
    temp_path = f"temp_verify_{file.filename}"
    try:
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        signal = convert_and_load_audio(temp_path)
        stranger_emb = auth_model.extract_embedding(signal)
        
        is_owner, score = auth_model.verify_robust(owner_embs, stranger_emb)
        latency = time.time() - start_time
        
        logger.info(f"Verify | Result: {'OWNER' if is_owner else 'STRANGER'} | Score: {score:.4f} | Latency: {latency:.2f}s")
        
        return {
            "is_owner": is_owner,
            "similarity_score": round(score, 4),
            "latency_seconds": round(latency, 2),
            "message": "Cửa đã mở! Chào mừng về nhà." if is_owner else "Cảnh báo: Kẻ lạ đột nhập!"
        }
    finally:
        if os.path.exists(temp_path): os.remove(temp_path)