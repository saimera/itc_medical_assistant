from urllib.parse import urlparse

from sqlalchemy import select

from app.medical_rag.db.models.chunks import Chunk
from app.medical_rag.db.models.documents import Document
from app.medical_rag.db.session import SessionLocal

DOCUMENT_METADATA = {
    "/profile/5/": {
        "source_scope": "itc_specific",
    },
    "/package/7902/": {
        "source_scope": "itc_specific",
        "cancer_type": "adrenal",
    },
    "/package/7901/": {
        "source_scope": "itc_specific",
        "cancer_type": "anal",
    },
    "/price-list/5/": {
        "source_scope": "itc_specific",
    },
    "/search-medical-pricings/Alternative-Medicine/": {
        "source_scope": "general",
    },
}


if __name__ == "__main__":
    with SessionLocal.begin() as session:
        documents = session.scalars(select(Document)).all()

        for document in documents:
            url = urlparse(document.source_url)

            if url.hostname not in {"www.placidway.com", "placidway.com"}:
                continue

            for path, fields in DOCUMENT_METADATA.items():
                if url.path.startswith(path):
                    # Update document metadata.
                    document.metadata_json = {
                        **(document.metadata_json or {}),
                        **fields,
                    }

                    # Find the chunks belonging to this document.
                    chunks = session.scalars(
                        select(Chunk).where(
                            Chunk.document_id == document.id
                        )
                    ).all()

                    # Copy the metadata labels into each chunk.
                    for chunk in chunks:
                        chunk.metadata_json = {
                            **(chunk.metadata_json or {}),
                            **fields,
                        }

                    print(
                        f"Updated {document.id} "
                        f"and {len(chunks)} chunks"
                    )
                    break