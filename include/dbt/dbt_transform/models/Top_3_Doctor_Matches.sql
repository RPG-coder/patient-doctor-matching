{{ config(materialized='table') }}

WITH candidates AS (
    SELECT
        f.intake_id,
        f.name AS patient_name,
        f.urgency,
        f.body_region,
        d.doctor_id,
        d.name AS doctor_name,
        d.speciality,
        d.location,
        d.total_patient_capacity,
        d.current_patient_capacity,
        d.next_availability,
        (d.total_patient_capacity - d.current_patient_capacity) AS available_capacity
    FROM {{ ref('Fact_Patient_Match_Criteria') }} f
    INNER JOIN {{ ref('Dim_Doctors') }} d ON f.specialty = d.speciality
    WHERE d.current_patient_capacity < d.total_patient_capacity
),

ranked AS (
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY intake_id
            ORDER BY next_availability ASC, available_capacity DESC
        ) AS match_rank
    FROM candidates
)

SELECT *
FROM ranked
WHERE match_rank <= 3
