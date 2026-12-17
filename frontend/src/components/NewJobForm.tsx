import { useState, type FormEvent } from "react";
import { api } from "../api";
import type { Customer } from "../types";

interface Props {
  customers: Customer[];
  perform: (action: () => Promise<unknown>) => Promise<boolean>;
}

export default function NewJobForm({ customers, perform }: Props) {
  const [open, setOpen] = useState(false);
  const [customerId, setCustomerId] = useState("");
  const [pickup, setPickup] = useState("");
  const [dropoff, setDropoff] = useState("");
  const [scheduled, setScheduled] = useState("");
  const [notes, setNotes] = useState("");

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    const ok = await perform(() =>
      api.createJob({
        customer_id: Number(customerId),
        pickup_address: pickup,
        dropoff_address: dropoff,
        // datetime-local gives local time without a zone; convert to UTC
        scheduled_at: scheduled ? new Date(scheduled).toISOString() : null,
        notes: notes || null,
      }),
    );
    if (ok) {
      setCustomerId("");
      setPickup("");
      setDropoff("");
      setScheduled("");
      setNotes("");
      setOpen(false);
    }
  }

  if (!open) return <button onClick={() => setOpen(true)}>+ New job</button>;

  return (
    <form className="new-job" onSubmit={handleSubmit}>
      <label>
        Customer
        <select value={customerId} onChange={(e) => setCustomerId(e.target.value)} required>
          <option value="">Select…</option>
          {customers.map((c) => (
            <option key={c.id} value={c.id}>
              {c.name}
            </option>
          ))}
        </select>
      </label>
      <label>
        Pickup address
        <input value={pickup} onChange={(e) => setPickup(e.target.value)} required />
      </label>
      <label>
        Drop-off address
        <input value={dropoff} onChange={(e) => setDropoff(e.target.value)} required />
      </label>
      <label>
        Scheduled (optional)
        <input
          type="datetime-local"
          value={scheduled}
          onChange={(e) => setScheduled(e.target.value)}
        />
      </label>
      <label>
        Notes (optional)
        <input value={notes} onChange={(e) => setNotes(e.target.value)} />
      </label>
      <div className="actions">
        <button type="submit">Create job</button>
        <button type="button" onClick={() => setOpen(false)}>
          Cancel
        </button>
      </div>
    </form>
  );
}