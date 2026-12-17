import { useState } from "react";
import { api } from "../api";
import type { Driver, Job, Vehicle } from "../types";

interface Props {
  job: Job;
  drivers: Driver[];
  vehicles: Vehicle[];
  perform: (action: () => Promise<unknown>) => Promise<boolean>;
}

export default function JobActions({ job, drivers, vehicles, perform }: Props) {
  const [assigning, setAssigning] = useState(false);
  const [driverId, setDriverId] = useState("");
  const [vehicleId, setVehicleId] = useState("");

  const availableDrivers = drivers.filter((d) => d.status === "available");
  const activeVehicles = vehicles.filter((v) => v.is_active);

  const cancel = (
    <button onClick={() => perform(() => api.setJobStatus(job.id, "cancelled"))}>
      Cancel job
    </button>
  );

  if (job.status === "pending") {
    if (!assigning) {
      return (
        <div className="actions">
          <button onClick={() => setAssigning(true)}>Assign</button>
          {cancel}
        </div>
      );
    }
    return (
      <form
        className="assign"
        onSubmit={async (e) => {
          e.preventDefault();
          const ok = await perform(() =>
            api.assignJob(job.id, Number(driverId), vehicleId ? Number(vehicleId) : null),
          );
          if (ok) setAssigning(false);
        }}
      >
        <select value={driverId} onChange={(e) => setDriverId(e.target.value)} required>
          <option value="">
            {availableDrivers.length === 0 ? "No drivers available" : "Driver…"}
          </option>
          {availableDrivers.map((d) => (
            <option key={d.id} value={d.id}>
              {d.name}
            </option>
          ))}
        </select>
        <select value={vehicleId} onChange={(e) => setVehicleId(e.target.value)}>
          <option value="">No vehicle</option>
          {activeVehicles.map((v) => (
            <option key={v.id} value={v.id}>
              {v.plate}
            </option>
          ))}
        </select>
        <button type="submit">Confirm</button>
        <button type="button" onClick={() => setAssigning(false)}>
          Back
        </button>
      </form>
    );
  }

  if (job.status === "assigned") {
    return (
      <div className="actions">
        <button onClick={() => perform(() => api.unassignJob(job.id))}>Unassign</button>
        {cancel}
      </div>
    );
  }

  if (job.status === "en_route") return <div className="actions">{cancel}</div>;

  return null;
}