from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class EmployeeCreate(BaseModel):
    employee_code: str = Field(min_length=1, max_length=32)
    name: str = Field(min_length=1, max_length=160)
    email: str | None = Field(default=None, max_length=320)
    pod_id: int | None = None
    is_active: bool = True

    @field_validator("employee_code", "name")
    @classmethod
    def strip_required_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be blank.")
        return value

    @field_validator("email")
    @classmethod
    def strip_email(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None

    @model_validator(mode="after")
    def active_employee_must_have_pod(self):
        if self.is_active and self.pod_id is None:
            raise ValueError("An active employee must belong to a pod.")
        return self


class EmployeeUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=160)
    email: str | None = Field(default=None, max_length=320)
    pod_id: int | None = None
    is_active: bool | None = None

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str | None) -> str | None:
        if value is None:
            return value
        value = value.strip()
        if not value:
            raise ValueError("Name cannot be blank.")
        return value

    @field_validator("email")
    @classmethod
    def strip_email(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None


class EmployeeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    employee_code: str
    name: str
    email: str | None
    pod_id: int | None
    pod_name: str | None
    is_active: bool


class PodCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    lead_employee_id: int
    is_active: bool = True

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Pod name cannot be blank.")
        return value


class PodUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    lead_employee_id: int | None = None
    is_active: bool | None = None

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str | None) -> str | None:
        if value is None:
            return value
        value = value.strip()
        if not value:
            raise ValueError("Pod name cannot be blank.")
        return value


class PodOut(BaseModel):
    id: int
    name: str
    lead_employee_id: int
    lead_employee_name: str
    employee_count: int
    is_active: bool
