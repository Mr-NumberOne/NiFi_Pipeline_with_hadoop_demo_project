-- Representing how the data looks after being ingested into PostgreSQL
INSERT INTO transactions (id, transaction_timestamp, sender, receiver, amount, currency, status) 
VALUES ('e4d1b2a3-f5c6-4d7e-8a9b-0c1d2e3f4a5b', '2024-05-05 10:00:00', 'User_4521', 'User_8892', 1250.50, 'USD', 'SUCCESS');

-- After transformation, it's queryable like this:
-- SELECT sender, SUM(amount) FROM transactions GROUP BY sender;
