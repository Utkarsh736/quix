class QuixError(Exception):
    """A user-facing failure: bad input, missing file, invalid spec."""


class ConfigError(QuixError):
    pass
