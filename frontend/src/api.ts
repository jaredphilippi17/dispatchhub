import type { Customer, Driver, Job, JobStatus, NewJob, Token, User, Vehicle } from "./types";

const TOKEN_KEY = "dispatchhub_token";

export const tokenStore = {
  get: () => localStorage.getItem(TOKEN_KEY),
  set: (token: string) => localStorage.setItem(TOKEN_KEY, token),
  clear: () => localStorage.removeItem(TOKEN_KEY),
};

export class ApiError extends Error {
  status: number;

  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers = new Headers(options.headers);
  const token = tokenStore.get();
  if (token) headers.set("Authorization", `Bearer ${token}`);
  if (typeof options.body === "string" && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  const res = await fetch(`/api${path}`, { ...options, headers });
  if (!res.ok) {
    let message = res.statusText;
    try {
      const data = await res.json();
      message =
        typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail);
    } catch {
      // response had no JSON body; keep the status text
    }
    throw new ApiError(res.status, message);
  }
  return res.json() as Promise<T>;
}

const post = (body?: unknown): RequestInit => ({
  method: "POST",
  body: body === undefined ? undefined : JSON.stringify(body),
});

export const api = {
  login: (email: string, password: string) =>
    // The backend's login endpoint expects form data, not JSON
    request<Token>("/auth/login", {
      method: "POST",
      body: new URLSearchParams({ username: email, password }),
    }),
  me: () => request<User>("/auth/me"),

  // Dispatcher
  listJobs: (status?: JobStatus) =>
    request<Job[]>(`/jobs?limit=200${status ? `&status=${status}` : ""}`),
  listCustomers: () => request<Customer[]>("/customers?limit=200"),
  listDrivers: () => request<Driver[]>("/drivers?limit=200"),
  listVehicles: () => request<Vehicle[]>("/vehicles?limit=200"),
  createJob: (data: NewJob) => request<Job>("/jobs", post(data)),
  assignJob: (id: number, driverId: number, vehicleId: number | null) =>
    request<Job>(`/jobs/${id}/assign`, post({ driver_id: driverId, vehicle_id: vehicleId })),
  setJobStatus: (id: number, status: JobStatus) =>
    request<Job>(`/jobs/${id}/status`, post({ status })),
  unassignJob: (id: number) => request<Job>(`/jobs/${id}/unassign`, post()),

  // Driver
  myJobs: () => request<Job[]>("/me/jobs"),
  setMyJobStatus: (id: number, status: JobStatus) =>
    request<Job>(`/me/jobs/${id}/status`, post({ status })),
};