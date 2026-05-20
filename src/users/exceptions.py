class UserError(Exception):
    def __init__(self, identifier: str | None = None) -> None:
        self.identifier = identifier


class UserAlreadyExists(UserError):
    pass


class UserNotFound(UserError):
    pass
