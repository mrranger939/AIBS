
from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class ImportStatus(str, Enum):
    UPLOADED = "UPLOADED"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    PARTIALLY_COMPLETED = "PARTIALLY_COMPLETED"
    FAILED = "FAILED"


class ImportFileType(str, Enum):
    PDF = "PDF"


@dataclass
class ImportRecord:
    import_id: str
    original_filename: str
    stored_filename: str
    file_type: ImportFileType
    file_size: int
    checksum: str
    status: ImportStatus
    uploaded_at: datetime
    schema_version: int = 1
