import {
  useEffect, useState, type ChangeEvent, type SubmitEvent,
} from 'react';
import { apiFetch } from '../api/client';
import type { Messages } from '../api/formErrors';
import { useForm } from '../hooks/useForm';
import { Field } from './Field';

function check(file: File | null): Messages {
  if (!file) return { photo: 'Choose a photo.' };
  if (file.size > 2 * 1024 * 1024) return { photo: 'Over 2 MB.' };
  return {};
}

type PhotoFormProps = { batchNo: string; onUploaded: () => void };

export function PhotoForm({ batchNo, onUploaded }: PhotoFormProps) {
  const { failure, sending, submit } = useForm({ photo: '' });
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState('');

  // free the old preview when it changes or the form closes
  useEffect(() => () => URL.revokeObjectURL(preview), [preview]);

  function handleChange(e: ChangeEvent<HTMLInputElement>) {
    const chosen = e.target.files?.[0] ?? null;
    setFile(chosen);
    setPreview(chosen ? URL.createObjectURL(chosen) : '');
  }

  function handleSubmit(e: SubmitEvent<HTMLFormElement>) {
    e.preventDefault();
    const body = new FormData(e.currentTarget);  // the file input
    submit(e.currentTarget, check(file), async () => {
      await apiFetch(
        `/api/batches/${encodeURIComponent(batchNo)}/photo`,
        { method: 'POST', body });  // fetch sets the Content-Type
      onUploaded();
    });
  }

  return (
    <form onSubmit={handleSubmit} className="my-2 max-w-sm">
      <Field label={`Delivery note photo for ${batchNo}`} name="photo"
        type="file" accept="image/jpeg,image/png"
        onChange={handleChange} error={failure.fields.photo} />
      {preview && <img src={preview} alt="Your chosen photo"
        className="mb-2 max-h-48 border" />}
      {failure.form && <p role="alert" className="text-red-700">
        {failure.form}</p>}
      <button type="submit" disabled={sending}
        className="rounded bg-brand-700 px-4 py-2 text-white
          hover:bg-brand-800 disabled:bg-brand-800">
        {sending ? 'Uploading...' : 'Upload photo'}
      </button>
    </form>
  );
}
