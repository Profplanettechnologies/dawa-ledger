import { useState, type SubmitEvent } from 'react';
import { apiFetch } from '../api/client';
import type { Messages } from '../api/formErrors';
import { useForm } from '../hooks/useForm';
import { Field } from './Field';

type Values = { quantity: string; dispensed_on: string };

// DispenseIn's rules (api/schemas.py), for quick help only
function check(v: Values): Messages {
  const errors: Messages = {};
  const n = Number(v.quantity);  // '' becomes 0
  if (!Number.isInteger(n) || n < 1 || n > 10_000) {
    errors.quantity = 'Enter a whole number from 1 to 10000.';
  }
  if (v.dispensed_on === '') errors.dispensed_on = 'Choose a date.';
  return errors;
}

// today as 2026-10-20, in local time
const today = () => new Date().toLocaleDateString('en-CA');

export function DispenseForm({ code, onDispensed }:
  { code: string; onDispensed: () => void }) {
  const { values, setValues, field, failure, sending, submit } =
    useForm<Values>(() => ({ quantity: '', dispensed_on: today() }));
  const [done, setDone] = useState('');

  function handleSubmit(e: SubmitEvent<HTMLFormElement>) {
    e.preventDefault();
    setDone('');
    submit(e.currentTarget, check(values), async () => {
      await apiFetch(
        `/api/medicines/${encodeURIComponent(code)}/dispense`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ ...values,
            quantity: Number(values.quantity) }),
        });
      setDone(`Dispensed ${values.quantity}.`);
      setValues({ ...values, quantity: '' });
      onDispensed();  // load the batches again from the API
    });
  }

  return (
    <form onSubmit={handleSubmit} className="my-4 max-w-sm">
      <Field label="Quantity" inputMode="numeric"
        {...field('quantity')} />
      <Field label="Date" type="date" {...field('dispensed_on')} />
      {failure.form && (
        <p role="alert" className="mb-2 text-red-700">{failure.form}</p>
      )}
      <button type="submit" disabled={sending}
        className="rounded bg-brand-700 px-4 py-2 text-white
          hover:bg-brand-800 disabled:bg-brand-800">
        {sending ? 'Dispensing...' : 'Dispense'}
      </button>
      <p role="status" className="mt-2">{done}</p>
    </form>
  );
}
