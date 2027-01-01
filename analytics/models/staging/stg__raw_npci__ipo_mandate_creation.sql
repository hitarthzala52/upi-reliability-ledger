SELECT 
    sr_no::smallint AS sr_no,
	make_date(year::int, month::int, 1) AS period_month,
	NULLIF(trim(remitter_bank), '') AS bank_name_raw,
	total_volume::bigint AS total_volume,
	approved_pct::decimal(5,2) AS approved_pct,
	bd_pct::decimal(5,2) AS bd_pct,
	td_pct::decimal(5,2) AS td_pct
FROM {{ source('raw_npci', 'ipo_mandate_creation')  }}