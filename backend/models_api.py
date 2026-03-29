import torch
from speechbrain.pretrained import EncoderClassifier

class VoiceAuthenticator:
    def __init__(self):
        print("Loading ECAPA-TDNN Model...")
        self.classifier = EncoderClassifier.from_hparams(
            source="speechbrain/spkrec-ecapa-voxceleb",
            savedir="models/ecapa_model"
        )
        self.cosine_similarity = torch.nn.CosineSimilarity(dim=-1, eps=1e-6)
        # Threshold tối ưu sau khi chạy file evaluate_eer.py
        self.THRESHOLD = 0.25 

    def extract_embedding(self, signal: torch.Tensor):
        with torch.no_grad():
            embeddings = self.classifier.encode_batch(signal)
            embeddings = torch.nn.functional.normalize(embeddings, p=2, dim=-1)
        return embeddings.squeeze()

    def verify_robust(self, owner_embeddings_list, stranger_emb):
        if not owner_embeddings_list:
            return False, 0.0
            
        scores = []
        for owner_emb in owner_embeddings_list:
            score = self.cosine_similarity(owner_emb.unsqueeze(0), stranger_emb.unsqueeze(0)).item()
            scores.append(score)
            
        # Lấy điểm trung bình của các sample để đưa ra quyết định ổn định nhất
        avg_score = sum(scores) / len(scores)
        is_owner = avg_score >= self.THRESHOLD
        
        return is_owner, avg_score