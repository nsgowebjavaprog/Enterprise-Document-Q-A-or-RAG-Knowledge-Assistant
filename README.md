# Enterprise-Document-Q-A-or-RAG-Knowledge-Assistant
This Project build by using Frontend, Backend, VectorDB, RAG, MlFlow
`
cd backend
python -m venv venv
venv\Scripts\activate
`

`
pip install -r requirements.txt
`
`
open docker then run
`

`
docker run --name rag-postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=rag_qa -p 5432:5432 -d postgres:16
`

![alt text](<Screenshot 2026-08-23 181051.png>)

`
check to running/not
`

`
docker ps
`

![alt text](<Screenshot 2026-08-23 174956.png>)

#### (If you ever restart your laptop, Postgres won't auto-start — just run docker start rag-postgres instead of the long command again.)

#### Backend Running:
`
uvicorn app.main:app --reload --port 8000
`

#### Application Working Like following:

1. Click Choose File, pick a .pdf or .txt document, click Upload Document.
2. Type a question about that document in the chat box and hit Ask or Enter.
3. The answer appears with a "Sources:" line showing which file it came from.

#### View MLflow tracking

`
cd backend
venv\Scripts\activate
mlflow ui --backend-store-uri ./mlruns
`


##### Restarting later / After some day's

`
docker start rag-postgres
cd C:\Projects\rag-doc-qa\backend
venv\Scripts\activate
uvicorn app.main:app --reload --port 8000
`

### Workign and Output Screens:
##### Using fastAPI for simple checking without frontend

![alt text](<Screenshot 2026-08-23 181503.png>)

![alt text](<Screenshot 2026-08-23 182207.png>)