from fastapi import HTTPException, status


class InvalidDocumentExtension(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Некорректное расширение документа. Допустим только формат `docx`.",
        )