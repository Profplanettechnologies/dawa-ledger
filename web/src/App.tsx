import { Link, Route, Routes } from 'react-router';
import { RequireAuth } from './auth/RequireAuth';
import { EnvBanner } from './components/EnvBanner';
import { LoginPage } from './pages/LoginPage';
import { MedicinePage } from './pages/MedicinePage';
import { MedicinesPage } from './pages/MedicinesPage';
import { NewMedicinePage } from './pages/NewMedicinePage';

export default function App() {
  return (
    <>
      <EnvBanner />
      <main className="mx-auto max-w-4xl p-4">
        <Link to="/" className="text-2xl font-bold text-brand-700">
          Dawa Ledger
        </Link>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route element={<RequireAuth />}>
            <Route path="/" element={<MedicinesPage />} />
            <Route path="/medicines/:code" element={<MedicinePage />} />
            <Route path="/medicines/new" element={<NewMedicinePage />} />
          </Route>
          <Route path="*" element={<p>No such page.</p>} />
        </Routes>
      </main>
    </>
  );
}
