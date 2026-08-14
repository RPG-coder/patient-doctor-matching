SELECT 
    intake_id, specialty, urgency, body_region
FROM {{ source('patient_intake', 'patient_intake_parsed') }}