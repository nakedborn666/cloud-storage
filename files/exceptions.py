class IncorrectUserIdError(Exception):
    pass


class IncorrectPathError(Exception):
    pass


class TooBigStoragePath(Exception):
    pass


class NotExistedDirectoryError(Exception):
    pass


class FolderAlreadyExistsError(Exception):
    pass


class NotExistedResourceError(Exception):
    pass


class ResourceAlreadyExists(Exception):
    pass


class NullContentError(Exception):
    pass


class IncorrectResourceTypeError(Exception):
    pass


class IncorrectSearchQueryError(Exception):
    pass
