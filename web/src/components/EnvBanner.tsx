const APP_ENV: string = import.meta.env.VITE_APP_ENV ?? 'production';

// A strip at the top of every page that is not the live site
export function EnvBanner() {
  if (APP_ENV === 'production') return null;
  return (
    <p className="bg-amber-200 px-4 py-1 text-center text-sm text-gray-900">
      {APP_ENV} build: API at {import.meta.env.VITE_API_URL}
    </p>
  );
}
