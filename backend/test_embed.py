from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")
texts = ["Python developer with FastAPI and machine learning experience",
         "Data scientist skilled in NLP and scikit-learn",
         "Chef with 5 years of restaurant experience"]
emb = model.encode(texts, normalize_embeddings=True)
print("shape:", emb.shape)
print("sim(0,1):", float(emb[0] @ emb[1]))
print("sim(0,2):", float(emb[0] @ emb[2]))