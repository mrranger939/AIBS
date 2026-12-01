import hashlib
import uuid
from datetime import datetime, timezone
from pathlib import Path
from tempfile import SpooledTemporaryFile
from typing import BinaryIO

from app.domain.imports import (
    ImportFileType,
    ImportRecord,
    ImportStatus,
)
from app.repositories.import_repository import FileSystemImportRepository


MAX_FILE_SIZE = 25 * 1024 * 1024
CHUNK_SIZE = 1024 * 1024


class InvalidPDFError(Exception):
    pass


class FileTooLargeError(Exception):
    pass


class ImportService:

    def __init__(self, repository: FileSystemImportRepository | None = None):
        self.repository = repository or FileSystemImportRepository()

    def create_import(
        self,
        source: BinaryIO,
        original_filename: str,
    ) -> ImportRecord:

        if not original_filename or Path(original_filename).suffix.lower() != ".pdf":
            raise InvalidPDFError("Only PDF files are accepted")

        checksum = hashlib.sha256()
        file_size = 0

        # Temporary storage avoids loading the entire PDF into memory.
        with SpooledTemporaryFile(max_size=1024 * 1024) as temporary:
            header = source.read(1024)

            if b"%PDF-" not in header:
                raise InvalidPDFError("The uploaded file is not a valid PDF")

            temporary.write(header)
            checksum.update(header)
            file_size += len(header)

            while chunk := source.read(CHUNK_SIZE):
                file_size += len(chunk)

                if file_size > MAX_FILE_SIZE:
                    raise FileTooLargeError(
                        "PDF file exceeds the 25 MB upload limit"
                    )

                checksum.update(chunk)
                temporary.write(chunk)

            temporary.seek(0)

            import_id = f"imp_{uuid.uuid4().hex}"
            stored_filename = f"{import_id}.pdf"

            pdf_path = self.repository.save_pdf(
                temporary,
                stored_filename,
            )

            record = ImportRecord(
                import_id=import_id,
                original_filename=Path(original_filename).name,
                stored_filename=stored_filename,
                file_type=ImportFileType.PDF,
                file_size=file_size,
                checksum=f"sha256:{checksum.hexdigest()}",
                status=ImportStatus.UPLOADED,
                uploaded_at=datetime.now(timezone.utc),
            )

            try:
                self.repository.save_manifest(record)
            except Exception:
                pdf_path.unlink(missing_ok=True)
                raise

            return record