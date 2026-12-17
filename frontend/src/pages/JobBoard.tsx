import { useCallback, useEffect, useState } from "react";
import { api } from "../api";
import JobActions from "../components/JobActions";
import NewJobForm from "../components/NewJobForm";
import type { Customer, Driver, Job, JobStatus, Vehicle } from "../types";
import { statusLabel } from "../utils";

const STATUSES: JobStatus[] = ["pending", "assigned", "en_route", "delivered", "cancelled"];

export default function JobBoard() {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [drivers, setDrivers] = useState<Driver[]>([]);
  const [vehicles, setVehicles] = useState<Vehicle[]>([]);
  const [status, setStatus] = useState<JobStatus | "">("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
  const [reloadKey, setReloadKey] = useState(0);

  const reload = useCallback(() => setReloadKey((k) => k + 1), []);

  // Runs an API action, shows any error, and always refreshes the board
  const perform = useCallback(
    async (action: () => Promise<unknown>): Promise<boolean> => {
      setActionError(null);
      try {
        await action();
        reload();
        return true;
      } catch (err) {
        setActionError(err instanceof Error ? err.message : "Action failed");
        reload();
        return false;
      }
    },
    [reload],
  );

  useEffect(() => {
    let cancelled = false;
    Promise.all([
      api.listJobs(status || undefined),
      api.listCustomers(),
      api.listDrivers(),
      api.listVehicles(),
    ])
      .then(([j, c, d, v]) => {
        if (cancelled) return;
        setJobs(j);
        setCustomers(c);
        setDrivers(d);
        setVehicles(v);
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
  }, [status, reloadKey]);

  const customerName = (id: number) => customers.find((c) => c.id === id)?.name ?? `#${id}`;
  const driverName = (id: number | null) =>
    id === null ? "—" : (drivers.find((d) => d.id === id)?.name ?? `#${id}`);
  const vehiclePlate = (id: number | null) =>
    id === null ? "—" : (vehicles.find((v) => v.id === id)?.plate ?? `#${id}`);

  return (
    <section>
      <div className="toolbar">
        <h2>Jobs</h2>
        <div className="actions">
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
                {statusLabel(s)}
              </option>
            ))}
          </select>
          <NewJobForm customers={customers} perform={perform} />
        </div>
      </div>

      {error && <p className="error">{error}</p>}
      {actionError && <p className="error">{actionError}</p>}

      {loading ? (
        <p>Loading…</p>
      ) : jobs.length === 0 ? (
        <p>No jobs found.</p>
      ) : (
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Customer</th>
              <th>Pickup</th>
              <th>Drop-off</th>
              <th>Status</th>
              <th>Driver</th>
              <th>Vehicle</th>
              <th>Scheduled</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {jobs.map((job) => (
              <tr key={job.id}>
                <td>{job.id}</td>
                <td>{customerName(job.customer_id)}</td>
                <td>{job.pickup_address}</td>
                <td>{job.dropoff_address}</td>
                <td>
                  <span className={`badge ${job.status}`}>{statusLabel(job.status)}</span>
                </td>
                <td>{driverName(job.driver_id)}</td>
                <td>{vehiclePlate(job.vehicle_id)}</td>
                <td>
                  {job.scheduled_at ? new Date(job.scheduled_at).toLocaleString() : "—"}
                </td>
                <td>
                  <JobActions
                    job={job}
                    drivers={drivers}
                    vehicles={vehicles}
                    perform={perform}
                  />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}