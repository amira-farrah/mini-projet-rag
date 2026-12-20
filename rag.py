import os
import re
import chromadb
from dotenv import load_dotenv
from groq import Groq
from index import DB_DIR, COLLECTION, get_model
load_dotenv()
TOP_K = 4
LLM_MODEL = "openai/gpt-oss-20b"
MIN_SCORE = 0.3
NO_ANSWER = "I don't have enough information in the documents to answer this question."
model = get_model()
client = chromadb.PersistentClient(path=DB_DIR)
collection = client.get_collection(COLLECTION)
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))
PROMPT_TEMPLATE = """You are an assistant about the date palm.
Answer the question using ONLY the context below.
If the answer is not in the context, answer exactly: "{no_answer}"
After each fact, cite the number of the source you used, like [1] or [2].
Context:
{context}
Question: {question}
Answer:"""
def retrieve(question, k=TOP_K):
    # question -> vector, then take the k closest chunks
    q_emb = model.encode([question], normalize_embeddings=True)
    res = collection.query(query_embeddings=q_emb.tolist(), n_results=k)
    chunks = []
    for i in range(len(res["ids"][0])):
        chunks.append({
            "id": res["ids"][0][i],
            "text": res["documents"][0][i],
            "source": res["metadatas"][0][i]["source"],
            "page": res["metadatas"][0][i]["page"],
            # cosine distance -> similarity
            "score": round(1 - res["distances"][0][i], 3)
        })
    return chunks
def build_prompt(question, chunks):
    # each chunk gets a number so the llm can cite it
    context = ""
    for i, c in enumerate(chunks, start=1):
        context += f"[{i}] ({c['source']}, page {c['page']})\n{c['text']}\n\n"
    return PROMPT_TEMPLATE.format(no_answer=NO_ANSWER, context=context, question=question)
def generate_answer(question, chunks):
    prompt = build_prompt(question, chunks)
    response = groq_client.chat.completions.create(
        model=LLM_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0
    )
    return response.choices[0].message.content
def ask(question, k=TOP_K):
    chunks = retrieve(question, k)
    # best chunk too far from the question -> no need to call the llm
    if len(chunks) == 0 or chunks[0]["score"] < MIN_SCORE:
        return {"answer": NO_ANSWER, "chunks": chunks, "sources": []}
    answer = generate_answer(question, chunks)
    # keep only the sources the llm really cited, like [1]
    numbers = sorted(set(int(n) for n in re.findall(r"\[(\d+)\]", answer)))
    sources = [f"{chunks[n-1]['source']} p.{chunks[n-1]['page']}" for n in numbers if 0 < n <= len(chunks)]
    return {"answer": answer, "chunks": chunks, "sources": sources}
if __name__ == "__main__":
    #question = "When is the best time to propagate dates from offshoots?"
    question = "What is the price of one kilo of Deglet Nour dates in Tunisia?"
    result = ask(question)
    print("question :", question)
    print("answer :", result["answer"])
    print("sources :", result["sources"])