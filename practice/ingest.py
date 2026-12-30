import glob, os
from rag import connect, embed

def chunk_markdown(path):
    """Split a markdown file into one chunk per '## ' section."""
    text = open(path, encoding="utf-8").read()
    chunks = []
    for part in text.split("\n## "):
        part = part.strip().lstrip("# ").strip()
        if part:
            title = part.splitlines()[0]
            chunks.append((title, part))
    return chunks

def main():
    chunks = []
    for path in sorted(glob.glob("clinic_docs/*.md")):
        for title, text in chunk_markdown(path):
            chunks.append((os.path.basename(path), title, text))
            print(f"  {os.path.basename(path)} -> {title}")

    vectors = embed([text for _, _, text in chunks])
    dim = len(vectors[0])                       # size of each vector, set by the model

    with connect() as conn:                     # commits automatically at the end
        conn.execute("DROP TABLE IF EXISTS faq_chunks")   # rebuild from scratch each run
        conn.execute(f"""CREATE TABLE faq_chunks (
            id SERIAL PRIMARY KEY,
            file TEXT NOT NULL,
            section TEXT NOT NULL,
            content TEXT NOT NULL,
            embedding vector({dim}) NOT NULL)""")
        with conn.cursor() as cur:
            cur.executemany(
                "INSERT INTO faq_chunks (file, section, content, embedding) VALUES (%s, %s, %s, %s)",
                [(f, s, t, v) for (f, s, t), v in zip(chunks, vectors)],
            )
    print(f"Indexed {len(chunks)} chunks as {dim}-number vectors in PostgreSQL.")

if __name__ == "__main__":
    main()