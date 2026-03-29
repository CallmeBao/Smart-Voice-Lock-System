import React, { useState, useRef } from 'react';
import './App.css';

const API_BASE_URL = "http://localhost:8000"; // Chú ý: Đảm bảo backend chạy ở port 8000

function App() {
  const [isRecording, setIsRecording] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const [status, setStatus] = useState({ type: 'idle', message: 'Hệ thống đang chờ...' });
  
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const currentModeRef = useRef(""); // 'enroll' hoặc 'verify'

  // Bắt đầu ghi âm
  const startRecording = async (mode) => {
    try {
      currentModeRef.current = mode;
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      
      mediaRecorderRef.current = new MediaRecorder(stream);
      audioChunksRef.current = [];

      mediaRecorderRef.current.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };

      // Khi kết thúc ghi âm, tự động gửi file lên server
      mediaRecorderRef.current.onstop = handleAudioUpload;

      mediaRecorderRef.current.start();
      setIsRecording(true);
      
      setStatus({
        type: 'info',
        message: mode === 'enroll' ? "Đọc to: 'Mở cửa cho tôi' (3-5s)" : "Xin hãy nói để xác thực..."
      });

    } catch (err) {
      console.error("Lỗi Micro:", err);
      setStatus({ type: 'error', message: 'Không thể truy cập Microphone. Vui lòng cấp quyền!' });
    }
  };

  // Dừng ghi âm (trigger sự kiện onstop ở trên)
  const stopRecording = () => {
    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== "inactive") {
      mediaRecorderRef.current.stop();
      // Tắt stream của micro để giải phóng tài nguyên trình duyệt
      mediaRecorderRef.current.stream.getTracks().forEach(track => track.stop());
      setIsRecording(false);
      setIsProcessing(true);
      setStatus({ type: 'info', message: 'AI đang xử lý...' });
    }
  };

  // Gửi audio lên FastAPI
  const handleAudioUpload = async () => {
    const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/webm' });
    const formData = new FormData();
    formData.append("file", audioBlob, "record.webm");

    const endpoint = currentModeRef.current === "enroll" ? "/enroll" : "/verify";

    try {
      const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        method: "POST",
        body: formData,
      });
      
      const result = await response.json();

      if (!response.ok) {
        throw new Error(result.detail || "Lỗi từ server");
      }

      // Xử lý UI dựa trên kết quả
      if (currentModeRef.current === "enroll") {
        setStatus({ type: 'success', message: result.message });
      } else {
        setStatus({
          type: result.is_owner ? 'success' : 'error',
          message: `${result.message}\nScore: ${result.similarity_score} | Latency: ${result.latency_seconds}s`
        });
      }

    } catch (error) {
      setStatus({ type: 'error', message: error.message || "Lỗi kết nối Server!" });
    } finally {
      setIsProcessing(false);
    }
  };

  return (
    <div className="app-container">
      <h2 className="title">🔐 SmartLock Core</h2>
      <p className="subtitle">Voice Authentication System - React Build</p>

      {!isRecording ? (
        <div className="button-group">
          <button 
            className="btn btn-enroll" 
            onClick={() => startRecording('enroll')}
            disabled={isProcessing}
          >
            ➕ Thêm Giọng (Enroll)
          </button>
          <button 
            className="btn btn-verify" 
            onClick={() => startRecording('verify')}
            disabled={isProcessing}
          >
            🔓 Mở Khóa (Verify)
          </button>
        </div>
      ) : (
        <button className="btn btn-record" onClick={stopRecording}>
          🎙️ Đang ghi âm... (Bấm để kết thúc)
        </button>
      )}

      <div className={`status-box status-${status.type}`}>
        {status.message}
      </div>
    </div>
  );
}

export default App;