# Mini projet RAG - date palm

Amira Farrah - 5eme Anglo

RAG app that answers questions about the date palm using only 4 pdfs (in the data folder), with the source and page.

## Documents used
- 2002-3217.pdf : https://naes.agnt.unr.edu/PMS/Pubs/2002-3217.pdf
- DatePalm_DateGardening.pdf : https://www.asu.edu/fm/documents/arboretum/DatePalm_DateGardening.pdf
- Red_Palm_Weevil_Factsheet_2024.pdf : https://planthealthportal.defra.gov.uk/assets/factsheets/Red_Palm_Weevil_Factsheet_2024.pdf
- az1021.pdf : https://www.extension.arizona.edu/sites/default/files/2024-08/az1021.pdf

## Files
- ingest.py : loading, cleaning and chunking
- index.py : embeddings + chroma
- rag.py : retrieval + prompt + answer with groq
- app.py : streamlit interface
- agent.py : agentic rag, the llm uses a search tool (like TP3)
- evaluate.py : 10 questions to compare normal rag and agent

## How to run
```
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```
create a .env file with your groq key :
```
GROQ_API_KEY=your_key
```
then :
```
python index.py
streamlit run app.py
```

