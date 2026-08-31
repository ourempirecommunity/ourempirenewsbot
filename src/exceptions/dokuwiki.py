class DokuWikiHTTPError(Exception):
    pass

class DokuWikiAPIError(Exception):
    pass


class DokuWikiUserExists(DokuWikiAPIError):
    pass

class DokuWikiUserNotFound(DokuWikiAPIError):
    pass