SELECT now() AT TIME ZONE 'UTC' AS observed_at_utc;
SELECT model_version, count(*),
 round(avg((decision = 'approve')::int), 3) AS approve,
 round(avg((decision = 'refer')::int), 3) AS refer,
 round(avg((decision = 'decline')::int), 3) AS decline,
 min(recorded_at), max(recorded_at)
FROM decisions GROUP BY 1 ORDER BY 1;
SELECT count(*) FILTER (WHERE reasons::text LIKE '%Personal status and sex%') AS citing_sex_status,
 count(*) AS referrals FROM decisions
WHERE model_version = 'scorecard-2026.11.0' AND decision = 'refer';
