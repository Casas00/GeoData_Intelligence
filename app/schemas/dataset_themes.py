
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DatasetThemeCreate(BaseModel):
    theme: str = Field(min_length=1, max_length=100)
    description: str = Field(min_length=1)


class DatasetThemeUpdate(BaseModel):
    description: str | None = Field(
        default= None
    )


class DatasetThemeResponse(BaseModel):
    theme_id: int
    theme: str
    theme_code: str
    description: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
