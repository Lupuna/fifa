class RatingError(Exception):
    def __init__(self, identifier: str | int | None = None) -> None:
        self.identifier = identifier


class InvalidRatingScore(RatingError):
    pass
