import { useEffect, useState } from 'react';
import {
  Link, useLocation, useNavigationType, useSearchParams,
} from 'react-router';
import { medicinesPath, type MedicineRow, type Page } from '../api/dawa';
import { LoadError } from '../components/LoadError';
import { WakeNotice } from '../components/WakeNotice';
import { useApi } from '../hooks/useApi';
import { useDebounce } from '../hooks/useDebounce';

export function MedicinesPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const urlQ = searchParams.get('q') ?? '';
  const page = Math.max(1, Number(searchParams.get('page')) || 1);
  const [load, retry] =
    useApi<Page<MedicineRow>>(medicinesPath(urlQ.trim(), page));

  // the box's own text: every key shows at once
  const [q, setQ] = useState(urlQ);
  const debouncedQ = useDebounce(q, 300);
  // any new address that is not the box's own write (Back, Forward,
  // a link, Previous or Next): the box follows the address
  const location = useLocation();
  const navigationType = useNavigationType();
  const [lastKey, setLastKey] = useState(location.key);
  if (location.key !== lastKey) {
    setLastKey(location.key);
    const ownWrite =
      navigationType === 'REPLACE' && location.state === 'search-box';
    if (!ownWrite) setQ(urlQ);
  }

  // 300 ms after the last key: the text goes into the address
  useEffect(() => {
    if (debouncedQ !== q || debouncedQ === urlQ) return;
    setSearchParams(debouncedQ ? { q: debouncedQ } : {},  // page 1
      { replace: true, state: 'search-box' });  // marked as ours
  }, [debouncedQ, q, urlQ, setSearchParams]);

  function show(nextQ: string, nextPage: number) {
    const next = new URLSearchParams();
    if (nextQ !== '') next.set('q', nextQ);
    if (nextPage > 1) next.set('page', String(nextPage));
    setSearchParams(next, { replace: true });
  }

  return (
    <>
      <label htmlFor="search">Search by name or code</label>
      <input id="search" type="search" value={q}
        onChange={(e) => setQ(e.target.value)}
        className="mb-4 block w-full rounded border p-2" />
      {load.status === 'loading' && <p role="status">Loading...</p>}
      <WakeNotice busy={load.status === 'loading'} />
      {load.status === 'error' && (
        <LoadError error={load.error} onRetry={retry} />
      )}
      {load.status === 'success' && (
        <>
          <p role="status">
            {load.data.total} medicines, page {page} of{' '}
            {Math.max(1, load.data.pages)}
          </p>
          <ul className="my-2 divide-y">
            {load.data.items.map((m) => (
              <li key={m.code} className="py-2">
                <Link to={`/medicines/${m.code}`}
                  className="text-brand-700 underline">
                  {m.name} {m.strength} ({m.code})
                </Link>{' '}
                {m.usable} usable
              </li>
            ))}
          </ul>
          <button type="button" disabled={page <= 1}
            onClick={() => show(urlQ, page - 1)}
            className="mr-2 rounded border px-3 disabled:opacity-50">
            Previous
          </button>
          <button type="button" disabled={page >= load.data.pages}
            onClick={() => show(urlQ, page + 1)}
            className="rounded border px-3 disabled:opacity-50">
            Next
          </button>
        </>
      )}
    </>
  );
}
