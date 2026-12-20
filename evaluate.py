import time
from rag import ask
from agent import ask_agent
# question, right page(s) (checked in the pdfs), a word that must be in the answer
TESTS = [
    ("How many eggs does a female red palm weevil lay?", ["Red_Palm_Weevil_Factsheet_2024.pdf p.6"], "300"),
    ("What is the best time for planting palms in Arizona?", ["az1021.pdf p.3"], "April"),
    ("When is the best time to propagate dates from offshoots?", ["2002-3217.pdf p.2", "DatePalm_DateGardening.pdf p.4"], "August"),
    ("Which months are good to take the baby plants off the mother date tree?", ["2002-3217.pdf p.2", "DatePalm_DateGardening.pdf p.4"], "August"),
    ("How big should an offshoot be before taking it from the mother palm?", ["2002-3217.pdf p.2", "DatePalm_DateGardening.pdf p.4"], "inches"),
    ("What can be used to detect the red palm weevil?", ["Red_Palm_Weevil_Factsheet_2024.pdf p.6"], "pheromone"),
    ("How long is an adult red palm weevil?", ["Red_Palm_Weevil_Factsheet_2024.pdf p.5"], "35"),
    ("How much nitrogen fertilizer should be applied to palms?", ["2002-3217.pdf p.2", "DatePalm_DateGardening.pdf p.4"], "1.5"),
    ("What is the Bayoud disease?", ["DatePalm_DateGardening.pdf p.2"], "95"),
    ("What can pollen be mixed with if there is not enough of it?", ["2002-3217.pdf p.2", "DatePalm_DateGardening.pdf p.3"], "flour"),
]
def evaluate():
    rows = []
    for question, good_pages, word in TESTS:
        r = ask(question)
        a = ask_agent(question)
        rag_pages = [f"{c['source']} p.{c['page']}" for c in r["chunks"]]
        # all the pages the agent saw in all its searches
        agent_pages = [res["source"] for s in a["steps"] for res in s["results"]]
        rows.append({
            "q": question[:45],
            "rag_retrieval": any(p in rag_pages for p in good_pages),
            "rag_source": any(p in r["sources"] for p in good_pages),
            "rag_answer": word.lower() in r["answer"].lower(),
            "agent_retrieval": any(p in agent_pages for p in good_pages),
            "agent_source": any(p in a["sources"] for p in good_pages),
            "agent_answer": word.lower() in a["answer"].lower(),
            "searches": len(a["steps"])
        })
        time.sleep(2)  # free groq plan
    return rows
if __name__ == "__main__":
    rows = evaluate()
    print(f"{'question':46}| rag : retr src ans | agent : retr src ans | searches")
    for x in rows:
        print(f"{x['q']:46}|       {int(x['rag_retrieval'])}    {int(x['rag_source'])}   {int(x['rag_answer'])}  |         {int(x['agent_retrieval'])}    {int(x['agent_source'])}   {int(x['agent_answer'])}  | {x['searches']}")
    print()
    for k in ["rag_retrieval", "rag_source", "rag_answer", "agent_retrieval", "agent_source", "agent_answer"]:
        print(k, ":", sum(x[k] for x in rows), "/", len(rows))