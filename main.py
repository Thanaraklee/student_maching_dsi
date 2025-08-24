import json
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# ------------------- Load model -------------------
model = SentenceTransformer("BAAI/bge-m3", device="cpu")

# ------------------- Load JSONL -------------------
def load_jsonl(file_path):
    data = []
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            data.append(json.loads(line))
    return data

seniors = load_jsonl("p_rahat.jsonl")
juniors = load_jsonl("n_rahat.jsonl")

# ------------------- Weights -------------------
weights = {"color": 0.25, "food": 0.25, "hobby": 0.25, "music": 0.25}

# ------------------- Embedding function -------------------
def get_field_embedding(text, split_words=True, split_sep="/"):
    if not text:
        return np.zeros(model.get_sentence_embedding_dimension())
    
    if split_words:
        segments = text.split(split_sep)
        segments = [seg.strip() for seg in segments if seg.strip()]
        if len(segments) == 0:
            return np.zeros(model.get_sentence_embedding_dimension())
        embs = [model.encode(seg) for seg in segments]
        return np.mean(embs, axis=0)
    else:
        return model.encode(text)

# ------------------- Precompute junior embeddings -------------------
junior_embeddings = {}
for junior in juniors:
    emb = {}
    for field in weights.keys():
        if field == "music":
            emb[field] = get_field_embedding(junior.get(field, ""), split_words=True, split_sep="/")
        else:
            emb[field] = get_field_embedding(junior.get(field, ""), split_words=True)
    junior_embeddings[junior["student_number"]] = {"embedding": emb, "payload": junior}

# ------------------- Matching 1:1 -------------------
matches = []
used_juniors = set()
special_senior = STUDENT_NUMBER # พี่ที่ต้องมี น้อง 2 คน
special_juniors = []
special_scores = []

for senior in seniors:
    senior_emb = {}
    for field in weights.keys():
        if field == "music":
            senior_emb[field] = get_field_embedding(senior.get(field, ""), split_words=True, split_sep="/")
        else:
            senior_emb[field] = get_field_embedding(senior.get(field, ""), split_words=True)

    if senior["student_number"] == special_senior:
        for _ in range(2):
            best_score = -1
            best_junior_id = None
            for junior_id, data in junior_embeddings.items():
                if junior_id in used_juniors:
                    continue
                score = 0
                for field, weight in weights.items():
                    sim = cosine_similarity(
                        senior_emb[field].reshape(1, -1),
                        data["embedding"][field].reshape(1, -1)
                    )[0][0]
                    score += weight * sim
                if score > best_score:
                    best_score = score
                    best_junior_id = junior_id
            if best_junior_id is not None:
                special_juniors.append(best_junior_id)
                special_scores.append(float(best_score))
                used_juniors.add(best_junior_id)
        matches.append({
            "senior_number": special_senior,
            "junior_number": special_juniors,
            "score": special_scores
        })
        continue

    best_score = -1
    best_junior_id = None
    for junior_id, data in junior_embeddings.items():
        if junior_id in used_juniors:
            continue
        score = 0
        for field, weight in weights.items():
            sim = cosine_similarity(
                senior_emb[field].reshape(1, -1),
                data["embedding"][field].reshape(1, -1)
            )[0][0]
            score += weight * sim
        if score > best_score:
            best_score = score
            best_junior_id = junior_id
    if best_junior_id is not None:
        matches.append({
            "senior_number": senior["student_number"],
            "junior_number": best_junior_id,
            "score": float(best_score)
        })
        used_juniors.add(best_junior_id)

# ------------------- Save results -------------------
with open("matches_1to1_special.json", "w", encoding="utf-8") as f:
    json.dump(matches, f, ensure_ascii=False, indent=2)

print("Saved matches_1to1_special.json")
