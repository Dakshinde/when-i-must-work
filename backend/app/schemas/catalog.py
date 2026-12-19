from pydantic import BaseModel, ConfigDict, Field, field_validator


class BrandCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    color: str | None = Field(default=None, min_length=7, max_length=7)
    is_active: bool = True

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Brand name cannot be blank.")
        return value

    @field_validator("color")
    @classmethod
    def validate_color(cls, value: str | None) -> str | None:
        if value is not None and (len(value) != 7 or not value.startswith("#") or any(c not in "0123456789abcdefABCDEF" for c in value[1:])):
            raise ValueError("Color must be a six-digit hexadecimal value such as #336699.")
        return value.upper() if value else None


class BrandUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    color: str | None = Field(default=None, min_length=7, max_length=7)
    is_active: bool | None = None

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str | None) -> str | None:
        if value is None:
            return value
        value = value.strip()
        if not value:
            raise ValueError("Brand name cannot be blank.")
        return value

    @field_validator("color")
    @classmethod
    def validate_color(cls, value: str | None) -> str | None:
        if value is not None and (len(value) != 7 or not value.startswith("#") or any(c not in "0123456789abcdefABCDEF" for c in value[1:])):
            raise ValueError("Color must be a six-digit hexadecimal value such as #336699.")
        return value.upper() if value else None


class BrandOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    color: str | None
    is_active: bool


class ProcessCreate(BaseModel):
    code: str = Field(min_length=1, max_length=16)
    name: str = Field(min_length=1, max_length=120)
    description: str | None = None
    is_active: bool = True

    @field_validator("code", "name")
    @classmethod
    def clean_required_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be blank.")
        return value


class ProcessUpdate(BaseModel):
    code: str | None = Field(default=None, min_length=1, max_length=16)
    name: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = None
    is_active: bool | None = None

    @field_validator("code", "name")
    @classmethod
    def clean_required_text(cls, value: str | None) -> str | None:
        if value is None:
            return value
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be blank.")
        return value


class ProcessOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    code: str
    name: str
    description: str | None
    is_active: bool


class BrandProcessCreate(BaseModel):
    brand_id: int = Field(gt=0)
    process_id: int = Field(gt=0)
    min_staff: int = Field(gt=0)
    is_active: bool = True
    holiday_operating: bool = False
    operating_weekdays: list[int] = Field(default_factory=lambda: [0, 1, 2, 3, 4, 5, 6])

    @field_validator("operating_weekdays")
    @classmethod
    def validate_weekdays(cls, value: list[int]) -> list[int]:
        if any(day < 0 or day > 6 for day in value):
            raise ValueError("Weekdays must use Python numbering: Monday=0 through Sunday=6.")
        if len(value) != len(set(value)):
            raise ValueError("Operating weekdays cannot contain duplicates.")
        return sorted(value)


class BrandProcessUpdate(BaseModel):
    min_staff: int | None = Field(default=None, gt=0)
    is_active: bool | None = None
    holiday_operating: bool | None = None
    operating_weekdays: list[int] | None = None

    @field_validator("operating_weekdays")
    @classmethod
    def validate_weekdays(cls, value: list[int] | None) -> list[int] | None:
        if value is None:
            return value
        if any(day < 0 or day > 6 for day in value):
            raise ValueError("Weekdays must use Python numbering: Monday=0 through Sunday=6.")
        if len(value) != len(set(value)):
            raise ValueError("Operating weekdays cannot contain duplicates.")
        return sorted(value)


class BrandProcessOut(BaseModel):
    id: int
    brand_id: int
    brand_name: str
    process_id: int
    process_code: str
    process_name: str
    min_staff: int
    is_active: bool
    holiday_operating: bool
    operating_weekdays: list[int]
