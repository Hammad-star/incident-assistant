from dotenv import load_dotenv
from openai import OpenAI
from search import RUNBOOK_DIR

load_dotenv()

def suggest_causes(alert, matches):
    notes = "\n".join((RUNBOOK_DIR / m["file"]).read_text() for m in matches[:2])
    client = OpenAI(timeout=30)
    response = client.responses.create(
        model="gpt-6-luna",
        instructions="Suggest up to 3 likely causes and a safe check for each. "
                     "Use the runbooks. If they don't cover it, say so.",
        input=f"Alert: {alert['service']}: {alert['message']}\nRunbooks:\n{notes}",
        max_output_tokens=1000,
    )
    return response.output_text
