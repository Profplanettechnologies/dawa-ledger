import { useState } from 'react';
import { useParams } from 'react-router';
import { apiUrl } from '../api/client';
import {
  batchesPath, medicinePath, type Batch, type Medicine, type Page,
} from '../api/dawa';
import { useAuth } from '../auth/authContext';
import { DispenseForm } from '../components/DispenseForm';
import { LoadError } from '../components/LoadError';
import { PhotoForm } from '../components/PhotoForm';
import { SupplierLink } from '../components/SupplierLink';
import { useApi } from '../hooks/useApi';

export function MedicinePage() {
  const { code = '' } = useParams();
  const [med, retryMed] = useApi<Medicine>(medicinePath(code));
  const [batches, retryBatches] =
    useApi<Page<Batch>>(batchesPath(code));
  const { auth } = useAuth();
  const pharmacist = auth.status === 'signedIn'
    && auth.user.role === 'pharmacist';
  const [photoFor, setPhotoFor] = useState('');  // a batch number

  if (med.status === 'loading') return <p role="status">Loading...</p>;
  if (med.status === 'error') {
    return <LoadError error={med.error} onRetry={retryMed} />;
  }
  const m = med.data;
  return (
    <>
      <h1 className="text-2xl font-bold">{m.name} {m.strength}</h1>
      <p>{m.code}, {m.form}, KSh {m.unit_price} each</p>
      {m.note && <p className="my-2 border-l-4 pl-2">Note: {m.note}</p>}
      <DispenseForm code={m.code} onDispensed={retryBatches} />
      {m.needs_fridge && <p>Store at 2 to 8 degrees C.</p>}
      <h2 className="mt-6 text-xl font-semibold">Batches</h2>
      {batches.status === 'loading' && <p role="status">Loading...</p>}
      {batches.status === 'error' && (
        <LoadError error={batches.error} onRetry={retryBatches} />
      )}
      {batches.status === 'success' && batches.data.total === 0 && (
        <p>No usable batches.</p>
      )}
      {batches.status === 'success' && (
        <ul>
          {batches.data.items.map((b) => (
            <li key={b.batch_no} className="py-2">
              {b.batch_no}: {b.quantity} left, expires {b.expires_on},
              from <SupplierLink supplier={b.supplier} />
              {b.photo_url && <img src={apiUrl(b.photo_url)}
                alt={`Delivery note for ${b.batch_no}`}
                className="h-24" />}
              {pharmacist && photoFor !== b.batch_no && (
                <button type="button"
                  onClick={() => setPhotoFor(b.batch_no)}
                  className="block rounded border px-2">Add photo</button>
              )}
              {photoFor === b.batch_no && (
                <PhotoForm batchNo={b.batch_no} onUploaded={() => {
                  setPhotoFor('');
                  retryBatches();  // the new photo_url
                }} />
              )}
            </li>
          ))}
        </ul>
      )}
    </>
  );
}
