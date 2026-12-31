import { safeHref } from '../api/links';
import type { Batch } from '../api/dawa';

export function SupplierLink({ supplier }: Pick<Batch, 'supplier'>) {
  const href = safeHref(supplier.website);
  if (!href) return <>{supplier.name}</>;  // plain text, no link
  return <a href={href} className="underline">{supplier.name}</a>;
}
