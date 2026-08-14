from datetime import datetime

from airflow import DAG
from airflow.operators.bash import BashOperator
from cosmos import DbtTaskGroup, ProjectConfig, ProfileConfig, ExecutionConfig
from cosmos.constants import ExecutionMode

DLT_PIPELINES_DIR = "/usr/local/airflow/include/dlt_pipelines"
DBT_PROJECT_DIR = "/usr/local/airflow/include/dbt/dbt_transform"

profile_config = ProfileConfig(
    profile_name="dbt_transform",
    target_name="dev",
    profiles_yml_filepath=f"{DBT_PROJECT_DIR}/profiles.yml",
)

with DAG(
    dag_id="patient_doctor_matching",
    start_date=datetime(2026, 1, 1),
    schedule=None,
    catchup=False,
) as dag:

    extract_mysql = BashOperator(
        task_id="extract_mysql_doctor_directory",
        bash_command=f"cd {DLT_PIPELINES_DIR} && python mysql_database_pipeline.py",
    )

    extract_patient_intake = BashOperator(
        task_id="extract_patient_intake_jsonl",
        bash_command=f"cd {DLT_PIPELINES_DIR} && python json_database_pipeline.py",
    )

    enrich_patient_intake = BashOperator(
        task_id="enrich_patient_intake_with_llm",
        bash_command="cd /usr/local/airflow/include/llm_enrichment && python parse_patient_intake.py",
        env={"OLLAMA_BASE_URL": "http://host.docker.internal:11434"},
    )

    transform_and_match = DbtTaskGroup(
        group_id="dbt_transform_and_match",
        project_config=ProjectConfig(DBT_PROJECT_DIR),
        profile_config=profile_config,
        execution_config=ExecutionConfig(execution_mode=ExecutionMode.LOCAL),
    )

    [extract_mysql, extract_patient_intake] >> enrich_patient_intake >> transform_and_match
