from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from app.db.base import Base
from app.models.document_status import (
    DocumentStatus,
)


if TYPE_CHECKING:
    from app.models.document_chunk import (
        DocumentChunk,
    )
    from app.models.user import User


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    owner_id: Mapped[int] = mapped_column(
        ForeignKey(
            "users.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    filename: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    storage_filename: Mapped[str] = (
        mapped_column(
            String(255),
            unique=True,
            nullable=False,
        )
    )

    content_type: Mapped[str] = (
        mapped_column(
            String(100),
            nullable=False,
        )
    )

    size_bytes: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default=(
            DocumentStatus
            .UPLOADED
            .value
        ),
    )

    error_message: Mapped[
        str | None
    ] = mapped_column(
        Text,
        nullable=True,
    )

    page_count: Mapped[
        int | None
    ] = mapped_column(
        Integer,
        nullable=True,
    )

    extracted_text: Mapped[
        str | None
    ] = mapped_column(
        Text,
        nullable=True,
    )

    processed_at: Mapped[
        datetime | None
    ] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at: Mapped[datetime] = (
        mapped_column(
            DateTime(timezone=True),
            nullable=False,
            server_default=func.now(),
        )
    )

    updated_at: Mapped[datetime] = (
        mapped_column(
            DateTime(timezone=True),
            nullable=False,
            server_default=func.now(),
            onupdate=func.now(),
        )
    )

    owner: Mapped["User"] = relationship(
        back_populates="documents"
    )

    chunks: Mapped[
        list["DocumentChunk"]
    ] = relationship(
        back_populates="document",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )