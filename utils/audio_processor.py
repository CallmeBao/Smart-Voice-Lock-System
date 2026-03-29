import os
from pydub import AudioSegment
import torchaudio

def convert_and_load_audio(temp_file_path: str, target_sr=16000):
    audio = AudioSegment.from_file(temp_file_path)
    wav_path = temp_file_path + ".wav"
    audio.export(wav_path, format="wav")
    
    signal, sr = torchaudio.load(wav_path)
    
    if sr != target_sr:
        resampler = torchaudio.transforms.Resample(orig_freq=sr, new_freq=target_sr)
        signal = resampler(signal)
    
    if signal.shape[0] > 1:
        signal = signal.mean(dim=0, keepdim=True)
        
    os.remove(wav_path)
    return signal