# Incident Assistant

When an alert fires, this API finds the relevant runbooks and asks an LLM to suggest likely causes and safe checks for a human to verify.

## Why

Alerts and runbooks often describe the same problem in different words. An on-call engineer then has to find the right runbook by hand.

## How it works

```mermaid
flowchart LR
    U[Engineer] -->|alert| A[FastAPI]
    A --> D[(SQLite)]
    A -->|alert and runbook text| E[OpenAI embeddings]
    E --> S[Rank runbooks]
    S -->|top 2 runbooks and alert| L[LLM]
    L -->|suggested causes| U
```

## Results

Top-result accuracy on 8 hand-written alert messages with 3 runbooks:

| Search method | Score |
|---|---|
| Keyword matching | 5/8 |
| Embeddings (`text-embedding-3-small`) | 7/8 |

This is a very small sample. It does not measure the quality of the LLM's suggestions.

## Endpoints

| Method and path | Purpose |
|---|---|
| `GET /health` | Health check |
| `POST /alerts` | Create an alert |
| `GET /alerts` | List alerts |
| `GET /alerts/{id}` | Get one alert |
| `GET /alerts/{id}/runbooks` | Keyword runbook search |
| `POST /alerts/{id}/diagnosis` | Embedding search plus LLM suggestion |

## Run it

You need Docker and an OpenAI API key with credit.

```bash
git clone https://github.com/Hammad-star/incident-assistant.git
cd incident-assistant
echo "OPENAI_API_KEY=your-key" > .env
docker build -t incident-assistant .
docker run --rm -p 127.0.0.1:8000:8000 --env-file .env \
  -e DB_PATH=/data/alerts.db -v incident-data:/data incident-assistant
```

Then open http://127.0.0.1:8000/docs.

## Tests and evaluation

With Python 3.10 and a virtual environment:

```bash
pip install -r requirements.txt
python -m pytest -v            # no API calls
python evaluate.py             # keyword search
python evaluate.py semantic    # embeddings, needs the API key
```

## Deployment

I deployed it manually with Docker on an AWS EC2 instance. The app listens only on the server's localhost and is reached through an SSH tunnel.

## Limitations

- No login or HTTPS endpoint, so it should not be exposed to the internet.
- Search always returns a runbook, even for an unrelated alert.
- Suggestions can be wrong. The model does not see real logs or metrics.
- Alert and runbook text is sent to OpenAI, so use only data you are allowed to share.
- Deployment is manual and runs on a single server.

## Next steps

Terraform, automated deployment, a larger evaluation set and feedback from a real user.

## How I built it

I built this with AI assistance, which wrote much of the code. I ran and debugged it, set up the Git and pull request workflow, and deployed it to AWS. All runbooks and alerts are made up.

## Example

![Diagnosis response showing matched runbooks and suggested causes](docs/diagnostic.png)
