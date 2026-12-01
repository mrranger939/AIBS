
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.domain.imports import ImportFileType, ImportStatus


class ImportResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    import_id: str
    original_filename: str
    stored_filename: str
    file_type: ImportFileType
    file_size: int = Field(gt=0, le=25 * 1024 * 1024)
    checksum: str
    status: ImportStatus
    uploaded_at: datetime
    schema_version: int


class ImportListResponse(BaseModel):
    items: list[ImportResponse]
    total: int
    page: int = Field(ge=1)
    page_size: int = Field(ge=1, le=100)
