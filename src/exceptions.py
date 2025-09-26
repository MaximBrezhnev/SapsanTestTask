from fastapi import HTTPException, status


class InvalidDocumentExtension(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Некорректное расширение документа. Допустим только формат `docx`.",
        )


class DocumentNotFound(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Документ с переданным `id` не найден.",
        )


class QuestionNotFound(HTTPException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Вопрос с переданным `id` не найден.",
        )
