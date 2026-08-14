SELECT 
    doctor_id, name,
    d.speciality_id, speciality, 
    d.location_id, location,
    total_patient_capacity, current_patient_capacity,
    next_availability
FROM {{ ref('stg_doctor') }} d 
LEFT JOIN {{ ref('stg_speciality') }} s ON d.speciality_id=s.speciality_id
LEFT JOIN {{ ref('stg_location') }} l ON d.location_id=l.location_id

