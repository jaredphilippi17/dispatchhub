from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models import DriverStatus, JobStatus, Role


class CustomerCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: str | None = Field(default=None, max_length=255)
    phone: str | None = Field(default=None, max_length=30)


class CustomerOut(CustomerCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime


class DriverCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    phone: str | None = Field(default=None, max_length=30)


class DriverOut(DriverCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: DriverStatus
    created_at: datetime


class VehicleCreate(BaseModel):
    plate: str = Field(min_length=1, max_length=20)
    description: str | None = Field(default=None, max_length=120)
    capacity_kg: int | None = Field(default=None, gt=0)


class VehicleOut(VehicleCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_active: bool


class JobCreate(BaseModel):
    customer_id: int
    pickup_address: str = Field(min_length=1, max_length=255)
    dropoff_address: str = Field(min_length=1, max_length=255)
    scheduled_at: datetime | None = None
    notes: str | None = None


class JobOut(JobCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    driver_id: int | None
    vehicle_id: int | None
    status: JobStatus
    created_at: datetime
    updated_at: datetime


class AssignRequest(BaseModel):
    driver_id: int
    vehicle_id: int | None = None


class StatusUpdate(BaseModel):
    status: JobStatus 


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserCreate(BaseModel):
    email: str = Field(max_length=255)
    password: str = Field(min_length=8, max_length=128)
    role: Role
    driver_id: int | None = None

    @model_validator(mode="after")
    def check_driver_link(self):
        if self.role == Role.DRIVER and self.driver_id is None:
            raise ValueError("driver_id is required for driver users")
        if self.role == Role.DISPATCHER and self.driver_id is not None:
            raise ValueError("dispatchers cannot be linked to a driver")
        return self


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    role: Role
    driver_id: int | None
    is_active: bool   