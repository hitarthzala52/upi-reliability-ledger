SELECT
    (period || '-01')::DATE AS period_month,
    NULLIF(TRIM(application_name), '') AS app_name_raw,
    customer_transaction_vol_mn::NUMERIC(18,2) AS customer_transaction_vol_mn,
    customer_transaction_value_cr::NUMERIC(18,2) AS customer_transaction_value_cr,
    b2c_transaction_vol_mn::NUMERIC(18,2) AS b2c_transaction_vol_mn,
    b2c_transaction_value_cr::NUMERIC(18,2) AS b2c_transaction_value_cr,
    b2b_transaction_vol_mn::NUMERIC(18,2) AS b2b_transaction_vol_mn,
    b2b_transaction_value_cr::NUMERIC(18,2) AS b2b_transaction_value_cr,
    total_vol_mn::NUMERIC(18,2) AS total_vol_mn,
    total_value_cr::NUMERIC(18,2) AS total_value_cr,
    onus_transaction_vol_mn::NUMERIC(18,2) AS onus_transaction_vol_mn,
    onus_transaction_value_cr::NUMERIC(18,2) AS onus_transaction_value_cr
FROM {{ source('raw_npci', 'upi_apps_monthly') }}