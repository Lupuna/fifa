class BookError(Exception):
    def __init__(self, identifier: str | None = None) -> None:
        self.identifier = identifier


class BookNotFound(BookError):
    pass
