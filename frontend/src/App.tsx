import type { ReactNode } from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import { useAuth } from "./auth";
import JobBoard from "./pages/JobBoard";
import Login from "./pages/Login";
import DriverView from "./pages/DriverView";

function RequireAuth({ children }: { children: ReactNode }) {
  const { user, loading } = useAuth();
  if (loading) return <p>Loading…</p>;
  if (!user) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

function Dashboard() {
  const { user, logout } = useAuth();
  return (
    <>
      <header className="topbar">
        <strong>DispatchHub</strong>
        <span>
          {user?.email} ({user?.role}){" "}
          <button onClick={logout}>Log out</button>
        </span>
      </header>
      <main>
        {user?.role === "dispatcher" ? (
          <JobBoard />
        ) : (
          <DriverView />
        )}
      </main>
    </>
  );
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route
        path="/"
        element={
          <RequireAuth>
            <Dashboard />
          </RequireAuth>
        }
      />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}