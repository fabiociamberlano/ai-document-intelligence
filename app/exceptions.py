class UserAlreadyExistsError(
    Exception
):
    pass


class InvalidDocumentFileError(
    Exception
):
    pass


class DocumentTooLargeError(
    Exception
):
    pass


class AIServiceError(
    Exception
):
    pass