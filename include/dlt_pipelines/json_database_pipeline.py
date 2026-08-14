import dlt
import json
from pathlib import Path

@dlt.resource
def get_patient_intake():
    with open(Path(__file__).resolve().parent.parent / "include" / "raw_data" / "patient_intake.jsonl", "r", encoding="utf-8") as file:
        for line in file:
            clean_text = line.strip()
            if clean_text:
                data = json.loads(clean_text)     
                yield data

pipeline = dlt.pipeline(
    pipeline_name="json_to_duckdb",
    destination="duckdb",
    dataset_name="patient_intake",
)

load_info = pipeline.run(
    get_patient_intake(),
    write_disposition="replace",
)

print(load_info)