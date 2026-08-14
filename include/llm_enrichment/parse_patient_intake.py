import os
from pathlib import Path
from typing import Literal

import duckdb
from langchain_ollama import ChatOllama
from pydantic import BaseModel, Field

WAREHOUSE_PATH = Path(__file__).resolve().parent.parent / "dbt" / "prod_warehouse.duckdb"
OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")


class ClinicalIntent(BaseModel):
    specialty: str = Field(description="The single best-matching specialty from the allowed list provided.")
    urgency: Literal["low", "medium", "high", "emergency"] = Field(
        description="How urgently the patient needs to be seen, based on their described symptoms."
    )
    body_region: str = Field(description="The primary body region or system the symptoms relate to, e.g. 'knee', 'chest', 'skin'.")


def get_allowed_specialties(con: duckdb.DuckDBPyConnection) -> list[str]:
    rows = con.sql("SELECT DISTINCT speciality FROM doctor_directory.specialities").fetchall()
    return [r[0] for r in rows]


def get_unparsed_intakes(con: duckdb.DuckDBPyConnection) -> list[tuple]:
    return con.sql(
        "SELECT intake_id, name, symptom_description FROM patient_intake.get_patient_intake"
    ).fetchall()


def build_llm() -> ChatOllama:
    llm = ChatOllama(model="llama3.1:8b", temperature=0, base_url=OLLAMA_BASE_URL)
    return llm.with_structured_output(ClinicalIntent)


def main():
    con = duckdb.connect(str(WAREHOUSE_PATH))
    allowed_specialties = get_allowed_specialties(con)
    intakes = get_unparsed_intakes(con)

    structured_llm = build_llm()

    system_prompt = (
        "You are a clinical intake triage assistant. Given a patient's free-text description of their "
        "symptoms, extract their clinical intent. You MUST choose `specialty` from exactly this list, "
        f"copied verbatim: {allowed_specialties}. "
        "Assess `urgency` based on severity/danger implied by the symptoms. "
        "Identify the `body_region` most relevant to the complaint."
    )

    results = []
    for intake_id, name, symptom_description in intakes:
        intent = structured_llm.invoke(
            [
                ("system", system_prompt),
                ("human", f"Patient symptom description: {symptom_description}"),
            ]
        )
        print(f"{intake_id} | {name!r} -> {intent}")
        results.append((intake_id, intent.specialty, intent.urgency, intent.body_region))

    con.execute("CREATE SCHEMA IF NOT EXISTS patient_intake")
    con.execute(
        """
        CREATE OR REPLACE TABLE patient_intake.patient_intake_parsed (
            intake_id VARCHAR,
            specialty VARCHAR,
            urgency VARCHAR,
            body_region VARCHAR
        )
        """
    )
    con.executemany(
        "INSERT INTO patient_intake.patient_intake_parsed VALUES (?, ?, ?, ?)",
        results,
    )
    print(f"\nWrote {len(results)} parsed record(s) to patient_intake.patient_intake_parsed")
    con.close()


if __name__ == "__main__":
    main()
