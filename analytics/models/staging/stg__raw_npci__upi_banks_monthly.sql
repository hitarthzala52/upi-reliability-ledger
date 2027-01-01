SELECT
    (period || '-01')::DATE AS period_month,
    NULLIF(TRIM(bank_name), '') AS bank_name_raw,
    vol_mn::NUMERIC(18, 2) AS volume_mn,
    value_cr::NUMERIC(18, 2) AS value_cr,
    is_total::BOOLEAN AS is_total
FROM {{ source('raw_npci', 'upi_banks_monthly')  }}
