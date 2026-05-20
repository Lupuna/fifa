class GenreError(Exception):
    def __init__(self, identifier: str | int | None = None) -> None:
        self.identifier = identifier


class GenreAlreadyExists(GenreError):
    pass


class GenreNotFound(GenreError):
    pass
