from sentence_transformers import SentenceTransformer, util

model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
sentences = [
    "When are you open?",
    "Qual é o horário de funcionamento?",
    "Do you accept insurance?",
    "Vocês aceitam plano de saúde?",
    "I love pizza",
]
vectors = model.encode(sentences, convert_to_tensor=True)
scores = util.cos_sim(vectors, vectors)
print("Each sentence became a list of", len(vectors[0]), "numbers\n")
for i, s in enumerate(sentences):
    print(f"{s[:35]:35}", " ".join(f"{scores[i][j]:.2f}" for j in range(len(sentences))))