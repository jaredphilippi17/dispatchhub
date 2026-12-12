import { useEffect, useState } from "react";
import { api } from "../api";
import type { Job, JobStatus } from "../types";

const STATUSES: JobStatus[] = [
  "pending",
  "assigned",
  "en_route",
  "delivered",
  "cancelled",
];

const label = (s: string) => s.replace("_", " ");

export default function JobBoard() {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [status, setStatus] = useState<JobStatus | "">("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    api
      .listJobs(status || undefined)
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
  }, [status]);

  return (
    <section>
      <div className="toolbar">
        <h2>Jobs</h2>
        <select
          value={status}
          onChange={(e) => {
            setLoading(true);
            setStatus(e.target.value as JobStatus | "");
          }}
        >
          <option value="">All statuses</option>
          {STATUSES.map((s) => (
            <option key={s} value={s}>
              {label(s)}
            </option>
          ))}
        </select>
      </div>

      {error && <p className="error">{error}</p>}
      {loading ? (
        <p>Loading…</p>
      ) : jobs.length === 0 ? (
        <p>No jobs found.</p>
      ) : (
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Pickup</th>
              <th>Drop-off</th>
              <th>Status</th>
              <th>Driver</th>
              <th>Scheduled</th>
            </tr>
          </thead>
          <tbody>
            {jobs.map((job) => (
              <tr key={job.id}>
                <td>{job.id}</td>
                <td>{job.pickup_address}</td>
                <td>{job.dropoff_address}</td>
                <td>
                  <span className={`badge ${job.status}`}>{label(job.status)}</span>
                </td>
                <td>{job.driver_id ?? "—"}</td>
                <td>
                  {job.scheduled_at
                    ? new Date(job.scheduled_at).toLocaleString()
                    : "—"}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}