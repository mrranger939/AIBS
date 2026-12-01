
import json
import shutil
from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from typing import BinaryIO

from app.config import IMPORT_PDF_DIR, IMPORT_MANIFEST_DIR
from app.domain.imports import ImportFileType, ImportRecord, ImportStatus


class FileSystemImportRepository:

    def __init__(self):
        self.pdf_dir = IMPORT_PDF_DIR
        self.manifest_dir = IMPORT_MANIFEST_DIR

    def save_pdf(self, source: BinaryIO, stored_filename: str) -> Path:
        if Path(stored_filename).name != stored_filename or not stored_filename.endswith(".pdf"):
            raise ValueError("Invalid stored PDF filename")

        self.pdf_dir.mkdir(parents=True, exist_ok=True)

        destination = self.pdf_dir / stored_filename
        temporary = destination.with_name(destination.name + ".tmp")

        try:
            with temporary.open("xb") as target:
                shutil.copyfileobj(source, target)

            temporary.replace(destination)
        finally:
            temporary.unlink(missing_ok=True)

        return destination

    def save_manifest(self, record: ImportRecord) -> None:
        self.manifest_dir.mkdir(parents=True, exist_ok=True)

        manifest_path = self.manifest_dir / f"{record.import_id}.json"
        temporary = manifest_path.with_name(manifest_path.name + ".tmp")

        data = asdict(record)
        data["file_type"] = record.file_type.value
        data["status"] = record.status.value
        data["uploaded_at"] = record.uploaded_at.isoformat()

        try:
            with temporary.open("x", encoding="utf-8") as file:
                json.dump(data, file, indent=4)

            temporary.replace(manifest_path)
        finally:
            temporary.unlink(missing_ok=True)

    def get_by_id(self, import_id: str) -> ImportRecord | None:
        manifest_path = self.manifest_dir / f"{import_id}.json"

        if not manifest_path.is_file():
            return None

        with manifest_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        data["file_type"] = ImportFileType(data["file_type"])
        data["status"] = ImportStatus(data["status"])
        data["uploaded_at"] = datetime.fromisoformat(data["uploaded_at"])

        return ImportRecord(**data)

    def get_all(self) -> list[ImportRecord]:
        if not self.manifest_dir.exists():
            return []

        imports = []

        for manifest_path in self.manifest_dir.glob("*.json"):
            import_record = self.get_by_id(manifest_path.stem)

            if import_record is not None:
                imports.append(import_record)

        return sorted(
            imports,
            key=lambda record: record.uploaded_at,
            reverse=True,
        )
