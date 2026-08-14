SELECT intake_id, received_at, name, symptom_description FROM {{ source('patient_intake', 'get_patient_intake') }}


