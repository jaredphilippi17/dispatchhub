import { useEffect, useState } from "react";
import { api } from "../api";
import type { Job, JobStatus } from "../types";
import { statusLabel } from "../utils";

const NEXT: Partial<Record<JobStatus, { status: JobStatus; label: string }>> = {
  assigned: { status: "en_route", label: "Start trip" },
  en_route: { status: "delivered", label: "Mark delivered" },
};

export default function DriverView() {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
  const [reloadKey, setReloadKey] = useState(0);

  useEffect(() => {
    let cancelled = false;
    api
      .myJobs()
      .then((data) => {
        if (cancelled) return;
        setJobs(data);
        setError(null);
      })
      .catch((err: Error) => {
        if (!cancelled) setError(err.message);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [reloadKey]);

  async function advance(job: Job, status: JobStatus) {
    setActionError(null);
    try {
      await api.setMyJobStatus(job.id, status);
    } catch (err) {
      setActionError(err instanceof Error ? err.message : "Action failed");
    }
    setReloadKey((k) => k + 1);
  }

  const active = jobs.filter((j) => j.status === "assigned" || j.status === "en_route");
  const history = jobs.filter((j) => j.status === "delivered" || j.status === "cancelled");

  if (loading) return <p>Loading…</p>;

  return (
    <section>
      <h2>My jobs</h2>
      {error && <p className="error">{error}</p>}
      {actionError && <p className="error">{actionError}</p>}

      {active.length === 0 ? (
        <p>No active jobs right now.</p>
      ) : (
        active.map((job) => {
          const next = NEXT[job.status];
          return (
            <article className="card" key={job.id}>
              <p>
                <strong>Job #{job.id}</strong>{" "}
                <span className={`badge ${job.status}`}>{statusLabel(job.status)}</span>
              </p>
              <p>
                <strong>Pickup:</strong> {job.pickup_address}
              </p>
              <p>
                <strong>Drop-off:</strong> {job.dropoff_address}
              </p>
              {job.scheduled_at && (
                <p>
                  <strong>Scheduled:</strong> {new Date(job.scheduled_at).toLocaleString()}
                </p>
              )}
              {job.notes && <p>{job.notes}</p>}
              {next && <button onClick={() => advance(job, next.status)}>{next.label}</button>}
            </article>
          );
        })
      )}

      {history.length > 0 && (
        <>
          <h3>History</h3>
          <ul>
            {history.map((job) => (
              <li key={job.id}>
                #{job.id}: {job.pickup_address} → {job.dropoff_address}{" "}
                <span className={`badge ${job.status}`}>{statusLabel(job.status)}</span>
              </li>
            ))}
          </ul>
        </>
      )}
    </section>
  );
}