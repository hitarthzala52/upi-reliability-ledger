SELECT
    (period || '-01')::DATE AS period_month,
    number_of_banks::INT AS number_of_banks,
    vol_mn::NUMERIC(18, 2) AS volume_mn,
    value_cr::NUMERIC(18, 2) AS value_cr
FROM {{ source('raw_npci', 'upi_ecosystem_monthly')  }}
