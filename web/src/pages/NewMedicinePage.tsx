import type { SubmitEvent } from 'react';
import { useNavigate } from 'react-router';
import { apiFetch } from '../api/client';
import type { Medicine } from '../api/dawa';
import type { Messages } from '../api/formErrors';
import { useAuth } from '../auth/authContext';
import { Field } from '../components/Field';
import { useForm } from '../hooks/useForm';

const EMPTY = { code: '', name: '', form: '', strength: '',
  unit_price: '', reorder_level: '' };

// MedicineIn's main rules; the server still checks everything
function check(v: typeof EMPTY): Messages {
  const errors: Messages = {};
  if (!/^[A-Z0-9]+-[A-Z0-9]+$/.test(v.code)) {
    errors.code = 'Capitals and digits with one dash, as CTZ-10.';
  }
  if (v.unit_price === '' || !(Number(v.unit_price) >= 0)) {
    errors.unit_price = 'Enter the price in KSh, such as 2.50.';
  }
  if (!/^\d+$/.test(v.reorder_level.trim())) {  // '' is not 0
    errors.reorder_level = 'Enter a whole number, such as 100.';
  }
  return errors;
}

export function NewMedicinePage() {
  const { auth } = useAuth();
  const navigate = useNavigate();
  const { values, field, failure, sending, submit } = useForm(EMPTY);

  if (auth.status === 'signedIn' && auth.user.role !== 'pharmacist') {
    return <p>Only a pharmacist can add a medicine.</p>;
  }

  function handleSubmit(e: SubmitEvent<HTMLFormElement>) {
    e.preventDefault();
    submit(e.currentTarget, check(values), async () => {
      const med = await apiFetch<Medicine>('/api/medicines', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ...values,
          strength: values.strength.trim() || null,
          reorder_level: Number(values.reorder_level) }),
      });
      navigate(`/medicines/${med.code}`);  // its page loads it fresh
    });
  }

  return (
    <form onSubmit={handleSubmit} className="mt-6 max-w-sm">
      <h1 className="text-xl font-bold">New medicine</h1>
      <Field label="Code" {...field('code')} />
      <Field label="Name" {...field('name')} />
      <Field label="Form, such as tablet" {...field('form')} />
      <Field label="Strength (optional)" {...field('strength')} />
      <Field label="Price per unit (KSh)" inputMode="decimal"
        {...field('unit_price')} />
      <Field label="Reorder level" inputMode="numeric"
        {...field('reorder_level')} />
      {failure.form && (
        <p role="alert" className="mb-2 text-red-700">{failure.form}</p>
      )}
      <button type="submit" disabled={sending}
        className="rounded bg-brand-700 px-4 py-2 text-white
          hover:bg-brand-800 disabled:bg-brand-800">
        {sending ? 'Saving...' : 'Add medicine'}
      </button>
    </form>
  );
}
