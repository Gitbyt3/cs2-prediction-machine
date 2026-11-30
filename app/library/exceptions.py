from aiohttp import ClientResponseError


class CS2APIError(Exception):
    resource = "Resource"  # used in the 404 message

    def __init__(self, message: str = "", details: dict | None = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}

    @property
    def status_code(self) -> int | None:
        """HTTP status from the upstream BO3.gg API, or None if it never answered with an error status.

        cs2api re-raises a bare Exception, so walk the cause/context chain for the aiohttp error.
        """
        e = self.__cause__ or self.__context__
        while e is not None:
            if isinstance(e, ClientResponseError):
                return e.status
            e = e.__cause__ or e.__context__
        return None


class PlayerAPIError(CS2APIError):
    resource = "Player"


class TeamAPIError(CS2APIError):
    resource = "Team"


class MatchAPIError(CS2APIError):
    resource = "Match"


class LiveSnapshotAPIError(MatchAPIError):
    resource = "Live snapshot"  # upstream 404s unless the match is live with coverage
