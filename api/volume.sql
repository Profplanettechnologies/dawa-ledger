-- Practice data at county scale: run once, on an empty database
\set ON_ERROR_STOP on
BEGIN;
SELECT setseed(0.42);  -- the same "random" rows on every run

INSERT INTO suppliers (name, town) VALUES ('Practice supplier', 'Kitui');

-- 5,000 catalogue lines from 25 names
INSERT INTO medicines (code, name, form, unit_price, reorder_level)
SELECT upper(left(name, 3)) || '-' || n, name, 'tablet', 1 + n % 90, 50
FROM (SELECT n, (ARRAY['Paracetamol', 'Paracetamol and codeine',
        'Amoxicillin', 'Metformin', 'Amlodipine', 'Omeprazole',
        'Ciprofloxacin', 'Ibuprofen', 'Cetirizine', 'Salbutamol',
        'Prednisolone', 'Metronidazole', 'Doxycycline', 'Losartan',
        'Atenolol', 'Propranolol', 'Furosemide', 'Diclofenac',
        'Albendazole', 'Cotrimoxazole', 'Fluconazole', 'Ceftriaxone',
        'Nifedipine', 'Paroxetine', 'Pantoprazole'
        ])[1 + n % 25] AS name
      FROM generate_series(1, 5000) AS n) AS catalogue;

-- 20,000 batches over four years; most are used up
INSERT INTO batches (medicine_id, supplier_id, batch_no, received_on,
                     expires_on, quantity, recalled)
SELECT 1 + n % 5000, 1, 'B' || n, date '2023-01-01' + n % 1500,
       date '2025-01-01' + n % 1500,
       CASE WHEN random() < 0.85 THEN 0
            ELSE 1 + floor(random() * 500)::integer END,
       random() < 0.01
FROM generate_series(1, 20000) AS n;

-- 50,000 dispensings in a year; half are the 20 busiest medicines
INSERT INTO dispensings (medicine_id, dispensed_on, quantity)
SELECT CASE WHEN random() < 0.5
            THEN 1 + floor(random() * 20)::integer
            ELSE 1 + floor(random() * 5000)::integer END,
       date '2026-03-15' + (n - 1) * 365 / 50000,
       1 + floor(random() * 30)::integer
FROM generate_series(1, 50000) AS n;
COMMIT;
ANALYZE suppliers, medicines, batches, dispensings;
