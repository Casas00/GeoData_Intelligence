from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class DatasetThemeCreate(BaseModel):
    theme: str = Field(max_length=100)
    theme_code: str = Field(max_length=10)

class DatasetThemeResponse(BaseModel):
    theme_id: int
    theme: str = Field(max_length=100)
    theme_code: str = Field(max_length=10)
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)