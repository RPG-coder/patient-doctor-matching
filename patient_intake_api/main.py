import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI
from pydantic import BaseModel

RAW_DATA_FILE = Path(__file__).resolve().parent.parent / "include" / "raw_data" / "patient_intake.jsonl"
RAW_DATA_FILE.parent.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Patient Intake API")


class PatientIntake(BaseModel):
    name: str
    symptom_description: str


@app.post("/intake")
def create_intake(patient_intake: PatientIntake):
    record = {
        "intake_id": str(uuid.uuid4()),
        "received_at": datetime.now(timezone.utc).isoformat(),
        **patient_intake.model_dump(),
    }

    with RAW_DATA_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")

    return {"message": "Successful!", "intake": record}
