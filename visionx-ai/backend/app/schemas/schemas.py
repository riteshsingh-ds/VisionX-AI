from pydantic import BaseModel, EmailStr, Field

class RegisterIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(default="", max_length=120)

class LoginIn(BaseModel):
    email: EmailStr
    password: str

class RefreshIn(BaseModel):
    refresh_token: str

class ZoneIn(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    polygon: list[list[float]] = Field(min_length=3, description="normalized 0..1 [x,y] points")
    classes: list[str] = []
    severity: str = Field(default="high", pattern="^(low|medium|high)$")

    from pydantic import field_validator as _fv
    @_fv("polygon")
    @classmethod
    def _norm(cls, v):
        if any(len(p) != 2 or not (0 <= p[0] <= 1 and 0 <= p[1] <= 1) for p in v): raise ValueError("polygon points must be [x,y] within 0..1")
        return v

class CameraIn(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    source_type: str = Field(pattern="^(webcam|stream)$")
    source: str = Field(default="", max_length=500)

class RuleIn(BaseModel):
    label: str = Field(min_length=1, max_length=80)
    min_count: int = Field(ge=1, le=10000)
    severity: str = Field(default="medium", pattern="^(low|medium|high)$")
