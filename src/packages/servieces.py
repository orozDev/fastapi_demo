from typing import Callable, Annotated, List

from fastapi import Depends
from sqlalchemy.orm import Session

from src.packages.database import get_db
import uuid
import shutil
from pathlib import Path
from fastapi import UploadFile, HTTPException, status
from src import settings


def injectRepository(repository) -> Callable:
    def launchRepository(db: Session = Depends(get_db)):
        return repository(db)

    return launchRepository




class FileService:

    @classmethod
    async def save_file(
        cls,
        base_dir: Path,
        file: UploadFile,
        is_image: bool = False,
        extensions: List[str] = [],
    ) -> str:
        """
        Validate and save a file to base_dir.
        Returns the relative URL path (e.g. /media/avatars/uuid.jpg).
        """
        if is_image:
            cls._validate_image_mime(file)

        if extensions:
            cls._validate_extension(extensions, file)

        await cls._validate_file_size(file)

        suffix = Path(file.filename).suffix.lower()
        filename = f"{uuid.uuid4().hex}{suffix}"
        dest = base_dir / filename

        # reset pointer after size validation consumed the file
        await file.seek(0)

        base_dir.mkdir(parents=True, exist_ok=True)
        with dest.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # build URL relative to MEDIA_ROOT
        relative = dest.relative_to(settings.MEDIA_ROOT)
        return f"{settings.MEDIA_URL}/{relative}"

    # ------------------------------------------------------------------ #
    #  Delete                                                              #
    # ------------------------------------------------------------------ #

    @classmethod
    def delete_file(cls, url_path: Optional[str]) -> None:
        """
        Delete a file given its URL path (e.g. /media/avatars/xyz.jpg).
        Silent no-op if path is empty or file doesn't exist.
        """
        if not url_path:
            return

        relative = url_path.removeprefix(settings.MEDIA_URL).lstrip("/")
        full_path = settings.MEDIA_ROOT / relative

        if full_path.exists() and full_path.is_file():
            full_path.unlink()

    @classmethod
    def replace_file(cls, old_url: Optional[str], new_url: str) -> None:
        """Convenience: delete the old file when replacing with a new one."""
        cls.delete_file(old_url)

    # ------------------------------------------------------------------ #
    #  Validators                                                          #
    # ------------------------------------------------------------------ #

    @classmethod
    def _validate_image_mime(cls, file: UploadFile) -> None:
        """Check MIME type is an allowed image type (sync — no file reading needed)."""
        if file.content_type not in settings.ALLOWED_IMAGE_TYPES:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=(
                    f'Unsupported image type "{file.content_type}". '
                    f"Allowed: {sorted(settings.ALLOWED_IMAGE_TYPES)}"
                ),
            )

    @classmethod
    def _validate_extension(cls, extensions: List[str], file: UploadFile) -> None:
        """
        Check the file's extension against an explicit allowlist.
        Extensions should be passed without a leading dot: ["jpg", "png", "pdf"].
        The check is case-insensitive.
        """
        if not file.filename:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Uploaded file has no filename.",
            )

        suffix = Path(file.filename).suffix.lstrip(".").lower()
        allowed = {ext.lower().lstrip(".") for ext in extensions}

        if suffix not in allowed:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=(
                    f'File extension ".{suffix}" is not allowed. '
                    f"Allowed: {sorted(allowed)}"
                ),
            )

    @classmethod
    async def _validate_file_size(cls, file: UploadFile) -> None:
        """
        Stream through the file in chunks to check its size.
        Raises 413 if it exceeds settings.MAX_FILE_SIZE_MB.
        Leaves the file pointer at EOF — caller must seek(0) before saving.
        """
        max_bytes = settings.MAX_FILE_SIZE_MB * 1024 * 1024
        chunk_size = 64 * 1024  # 64 KB
        total = 0

        while chunk := await file.read(chunk_size):
            total += len(chunk)
            if total > max_bytes:
                raise HTTPException(
                    status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                    detail=(
                        f"File size exceeds the {settings.MAX_FILE_SIZE_MB} MB limit."
                    ),
                )
