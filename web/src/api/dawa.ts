export type Page<T> = {
  items: T[];
  page: number;
  per_page: number;
  total: number;
  pages: number;
};

export type Medicine = {
  code: string;
  name: string;
  form: string;
  strength: string | null;
  unit_price: string;   // "6.50": exact, so sent as a string
  reorder_level: number;
  needs_fridge: boolean;
  note: string | null;
};

export type MedicineRow = Medicine & { usable: number };

export function medicinesPath(q: string, page: number) {
  const params = new URLSearchParams({ page: String(page) });
  if (q.length >= 2) params.set('q', q);   // the API's minimum
  return `/api/medicines?${params}`;
}

export type Batch = {
  batch_no: string;
  medicine: { code: string; name: string };
  supplier: { name: string; town: string; website: string | null };
  received_on: string;
  expires_on: string;
  quantity: number;
  recalled: boolean;
  photo_url: string | null;  // "/api/files/..." or null
};

export function medicinePath(code: string) {
  return `/api/medicines/${encodeURIComponent(code)}`;
}

export function batchesPath(code: string) {
  return `/api/batches?${new URLSearchParams({ medicine: code })}`;
}
