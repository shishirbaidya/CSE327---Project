class DomainError(Exception):
    """A business rule was broken (e.g. reserving an item that is already reserved). Becomes HTTP 409."""
