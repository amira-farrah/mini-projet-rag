import json
import re
from rag import retrieve, groq_client, LLM_MODEL, NO_ANSWER
MAX_STEPS = 5
AGENT_MODEL = "openai/gpt-oss-120b"
tools = [{
    "type": "function",
    "function": {
        "name": "search_documents",
        "description": "Search the date palm documents and return the most relevant passages with their source and page.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "search query in english, use the words of the documents (ex: offshoots, pups)"}
            },
            "required": ["query"]
        }
    }
}]
SYSTEM_PROMPT = f"""You are an assistant about the date palm.
Always use the search_documents tool before answering.
You can call it several times with different queries if the question has several parts or if the results are not good.
Answer only with the information found by the tool.
After each fact, cite the source like (2002-3217.pdf p.2).
If the results don't contain the answer, answer exactly: "{NO_ANSWER}\""""
def search_documents(query):
    # same retrieval as rag.py, the agent just chooses the query
    chunks = retrieve(query)
    return [{"source": f"{c['source']} p.{c['page']}", "score": c["score"], "text": c["text"]} for c in chunks]
def ask_agent(question):
    messages = [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": question}]
    steps = []
    # bounded loop like in TP3
    for step in range(MAX_STEPS):
        try:
            response = groq_client.chat.completions.create(
                model=AGENT_MODEL, messages=messages, tools=tools, tool_choice="auto", temperature=0
            )
        except Exception as e:
            # sometimes groq can't read the tool call, try again (it still counts as a step)
            print("  api error, try again :", type(e).__name__)
            continue
        msg = response.choices[0].message
        if not msg.tool_calls:
            answer = msg.content
            sources = sorted(set(re.findall(r"[\w\-]+\.pdf p\.\d+", answer)))
            return {"answer": answer, "sources": sources, "steps": steps}
        messages.append(msg)
        for call in msg.tool_calls:
            query = json.loads(call.function.arguments)["query"]
            results = search_documents(query)
            steps.append({"query": query, "results": results})
            messages.append({"role": "tool", "tool_call_id": call.id, "content": json.dumps(results)})
    return {"answer": "stopped : too many steps", "sources": [], "steps": steps}
if __name__ == "__main__":
    for question in ["Which months are good to take the baby plants off the mother date tree?",
                     "How many tons of dates does Tunisia export each year?"]:
        result = ask_agent(question)
        print("\nquestion :", question)
        for s in result["steps"]:
            print("  search :", s["query"], "->", [r["source"] for r in s["results"]])
        print("answer :", result["answer"])
        print("sources :", result["sources"])