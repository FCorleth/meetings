import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class VoiceProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    provider: str = Field(min_length=1)
    created_at: datetime
    updated_at: datetime
