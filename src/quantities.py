"""Exact rational transformations on positive-scale quantities."""

import re
from fractions import Fraction


def convert(request, ratio):
    """Return normalized values. Original lexical records stay in the query."""

    def number(value):
        if not isinstance(value, str) or not re.fullmatch(
            r"[+-]?(?:\d+(?:\.\d+)?|\d+/\d+)", value
        ):
            raise ValueError("invalid number")
        result = Fraction(value)
        if result < 0:
            raise ValueError("negative length or uncertainty")
        return result

    value = number(request["value"])
    output = {"value": str(value * ratio)}
    if "interval" in request:
        low, high = map(number, request["interval"])
        if low > high:
            raise ValueError("reversed endpoints")
        output["interval"] = [str(low * ratio), str(high * ratio)]
    if "event" in request:
        event = request["event"]
        required = ("id", "bearer", "property", "time", "conditions", "reporter")
        if not all(event.get(k) for k in required) or not (
            event.get("method") or event.get("instrument")
        ):
            raise ValueError("missing context")
        output.update(event=event, uncertainty="unknown")
        if "uncertainty" in request:
            output["uncertainty"] = str(number(request["uncertainty"]) * abs(ratio))
        if "resolution" in request:
            output["resolution"] = str(number(request["resolution"]) * abs(ratio))
    elif "uncertainty" in request or "resolution" in request:
        raise ValueError("missing measurement event")
    return output
