"""
COM Access Helpers
------------------
SolidWorks exposes some members as properties and others as methods, and it
varies between API versions. ``callable()`` cannot be used to tell them apart
because a late-bound COM object (CDispatch) is itself callable.

These helpers detect real Python method wrappers instead, so reading a member
that returns an object (e.g. ``GetNextFeature``) is never invoked by mistake.
"""

import types

_METHOD_TYPES = (types.MethodType, types.BuiltinMethodType)


def com_get(obj, name, default=None):
    """
    Read a COM member that may be exposed as a property or as a method.

    Args:
        obj: COM object to read from
        name: Member name
        default: Value returned when the member is missing or raises

    Returns:
        The member value, or the result of calling it when it is a method
    """
    try:
        value = getattr(obj, name)
    except Exception:
        return default

    if isinstance(value, _METHOD_TYPES):
        try:
            return value()
        except Exception:
            return default

    return value
