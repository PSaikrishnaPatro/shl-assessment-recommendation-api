# SHL Assessment Recommendation API

An AI-powered conversational recommendation system that helps recruiters and hiring managers identify the most suitable SHL assessments based on hiring requirements.

The application combines semantic search using Sentence Transformers with Google's Gemini LLM to understand hiring needs, retrieve relevant SHL assessments, ask clarifying questions when necessary, and provide structured recommendations through a FastAPI REST API.

---

## Features

- AI-powered conversational assessment recommendations
- Semantic search using Sentence Transformers
- Google Gemini integration for natural conversations
- FastAPI REST API
- Swagger API documentation
- Supports multi-turn conversations
- Handles vague queries by asking clarifying questions
- Supports assessment comparisons
- Returns structured JSON responses
- Uses a local SHL assessment catalog for retrieval

---

## Project Structure

```text
shl-recommender/
│
├── app/
│   ├── agent.py
│   ├── retriever.py
│   └── main.py
│
├── data/
│   └── catalog.json
│
├── scripts/
│   ├── test_agent.py
│   └── test_retriever.py
│
├── requirements.txt
├── .env
└── README.md
```

---

## Technologies Used

- Python 3.11+
- FastAPI
- Google Gemini API
- Sentence Transformers
- NumPy
- Pydantic
- Uvicorn

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/shl-recommender.git

cd shl-recommender
```

---

### 2. Create a virtual environment

Windows

```bash
python -m venv venv
venv\Scripts\activate
```

Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

---

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

### 4. Create a .env file

```text
GEMINI_API_KEY=YOUR_API_KEY
```

Generate an API key from:

https://aistudio.google.com/app/apikey

---

## Running the Application

Start the FastAPI server:

```bash
uvicorn app.main:app --reload
```

The server starts at:

```
http://127.0.0.1:8000
```

Swagger Documentation:

```
http://127.0.0.1:8000/docs
```

---

## API Endpoints

### GET /health

Checks API health.

Response

```json
{
  "status": "ok"
}
```

---

### POST /chat

Provides assessment recommendations.

Request

```json
{
  "messages": [
    {
      "role": "user",
      "content": "Hiring a Python developer with SQL skills"
    }
  ]
}
```

Example Response

```json
{
  "reply": "For a Python developer with SQL skills, I recommend the following assessments to measure their technical knowledge.",
  "recommendations": [
    {
      "name": "Python (New)",
      "url": "https://www.shl.com/solutions/products/product-catalog/view/python-new/",
      "test_type": "K"
    },
    {
      "name": "SQL (New)",
      "url": "https://www.shl.com/solutions/products/product-catalog/view/sql-new/",
      "test_type": "K"
    }
  ],
  "end_of_conversation": false
}
```

---

## Conversation Capabilities

The assistant supports:

### Clarification

User:

> I need an assessment.

Assistant:

> What role are you hiring for?

---

### Recommendations

User:

> Hiring a Python developer with SQL skills.

Assistant:

Returns the most relevant SHL assessments.

---

### Refinement

User:

> Also include a personality assessment.

Assistant:

Updates recommendations without restarting the conversation.

---

### Comparison

User:

> Difference between OPQ32 and OPQ32r?

Assistant:

Provides a comparison using catalog information.

---

### Off-topic Requests

User:

> What salary should I offer?

Assistant:

Politely refuses and redirects to SHL assessment selection.

---

## Retrieval Pipeline

1. Load SHL assessment catalog
2. Generate embeddings using Sentence Transformers
3. Embed the user's hiring query
4. Perform cosine similarity search
5. Retrieve the most relevant assessments
6. Pass retrieved context to Gemini
7. Generate structured recommendations
8. Validate returned assessments against the catalog
9. Return JSON response

---

## Design Decisions

### Semantic Search

Instead of keyword matching, embeddings are used to understand the meaning of recruiter queries, improving recommendation quality.

### Retrieval-Augmented Generation (RAG)

Only relevant assessments are supplied to Gemini, reducing hallucinations and ensuring recommendations come from the SHL catalog.

### Catalog Validation

Every recommendation returned by Gemini is validated against the local catalog before being sent to the client.

### Startup Initialization

The assessment catalog and embeddings are loaded once during application startup for fast inference.

---

## Future Improvements

- Full SHL catalog integration
- Assessment filtering
- Hybrid search (semantic + keyword)
- Redis caching
- Conversation memory persistence
- Docker deployment
- Authentication
- Unit tests
- CI/CD pipeline

---

## Author

**P. Saikrishna Patro**

LinkedIn:
https://www.linkedin.com/in/p-saikrishna-patro-2003psp

GitHub:
https://github.com/PSaikrishnaPatro

---

## License

This project was developed for the SHL AI Intern Assignment and is intended for educational and evaluation purposes.