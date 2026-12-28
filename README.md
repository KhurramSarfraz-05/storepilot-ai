# StorePilot AI

AI customer support agent for online stores, with human approval for returns.

## Features
- Product price and stock from the database
- Order status after matching order number and email
- Return requests under a 14-day policy
- Admin approves or rejects each return

## Tech
React (Vite), FastAPI, LangGraph via LangChain, Groq (gpt-oss-20b), PostgreSQL, pytest

## Safety
- The LLM cannot run SQL; it only calls fixed tools
- Parameterized queries
- Return rules are enforced in code
- The agent has no approve tool

## Run locally
1. Create a PostgreSQL database `storepilot`, then run `backend/schema.sql` and `backend/seed.sql`
2. Add `backend/.env` with `DB_PASSWORD`, `GROQ_API_KEY`, `ADMIN_KEY`
3. In `backend`: `pip install -r requirements.txt`, then `uvicorn main:app --reload`
4. In `frontend`: `npm install`, then `npm run dev`
5. Admin page: `http://localhost:5173/#admin`

## Tests
Load the demo data, then run `python -m pytest -v` in `backend` (10 tests).

## Limitations
Demo project: order number + email is basic verification, there is no rate
limiting, and the LLM can still word answers wrongly.