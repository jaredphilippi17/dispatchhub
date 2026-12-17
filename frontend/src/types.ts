export type JobStatus =
  | "pending"
  | "assigned"
  | "en_route"
  | "delivered"
  | "cancelled";

export type Role = "dispatcher" | "driver";

export interface Job {
  id: number;
  customer_id: number;
  driver_id: number | null;
  vehicle_id: number | null;
  pickup_address: string;
  dropoff_address: string;
  status: JobStatus;
  scheduled_at: string | null;
  notes: string | null;
  created_at: string;
  updated_at: string;
}

export interface User {
  id: number;
  email: string;
  role: Role;
  driver_id: number | null;
  is_active: boolean;
}

export interface Token {
  access_token: string;
  token_type: string;
}

export type DriverStatus = "available" | "on_job" | "off_duty";

export interface Customer {
  id: number;
  name: string;
  email: string | null;
  phone: string | null;
  created_at: string;
}

export interface Driver {
  id: number;
  name: string;
  phone: string | null;
  status: DriverStatus;
  created_at: string;
}

export interface Vehicle {
  id: number;
  plate: string;
  description: string | null;
  capacity_kg: number | null;
  is_active: boolean;
}

export interface NewJob {
  customer_id: number;
  pickup_address: string;
  dropoff_address: string;
  scheduled_at: string | null;
  notes: string | null;
}