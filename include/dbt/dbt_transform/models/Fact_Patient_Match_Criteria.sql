{{ config(materialized='table') }}

SELECT
    i.intake_id,
    i.name,
    i.received_at,
    p.specialty,
    p.urgency,
    p.body_region
FROM {{ ref('stg_patient_intake') }} i
INNER JOIN {{ ref('stg_patient_intake_parsed') }} p ON i.intake_id = p.intake_id
