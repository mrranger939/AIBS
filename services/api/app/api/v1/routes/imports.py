
from fastapi import APIRouter, File, HTTPException, Query, UploadFile, status

from app.schemas.imports import ImportListResponse, ImportResponse
from app.services.import_service import (
    FileTooLargeError,
    ImportService,
    InvalidPDFError,
)

router = APIRouter(prefix="/imports", tags=["Imports"])

import_service = ImportService()


@router.post(
    "",
    response_model=ImportResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_import(file: UploadFile = File(...)):
    try:
        if not file.filename:
            raise InvalidPDFError("Filename is required")

        return import_service.create_import(
            source=file.file,
            original_filename=file.filename,
        )

    except InvalidPDFError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    except FileTooLargeError as exc:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail=str(exc),
        ) from exc

    finally:
        await file.close()


@router.get("", response_model=ImportListResponse)
async def list_imports(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
):
    records = import_service.repository.get_all()

    total = len(records)
    start = (page - 1) * page_size

    return ImportListResponse(
        items=records[start:start + page_size],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{import_id}", response_model=ImportResponse)
async def get_import(import_id: str):
    record = import_service.repository.get_by_id(import_id)

    if record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Import not found",
        )

    return record
