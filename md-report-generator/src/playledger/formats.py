"""value formats and conditions of the session format"""

from playledger.session import PlayledgerError


def format_value(value, kind="text"):
    """
    :param value: string or number of a run field
    :param kind: one of text, fixed1, signed1
    :return: value as the report prints it
    :raises PlayledgerError: on a string given a number format
    """
    if kind == "text":
        if not isinstance(value, float):
            return str(value)
        text = "{:.1f}".format(value)
        if text.endswith(".0"):
            text = text[:-2]
        return "0" if text == "-0" else text

    if isinstance(value, str):
        raise PlayledgerError(
            'format {} needs a number, got "{}"'.format(kind, value)
        )
    if kind == "fixed1":
        return "{:.1f}".format(value)

    # signed1: no negative zero
    text = "{:+.1f}".format(value)
    return "+0.0" if text == "-0.0" else text


def is_met(condition, fields):
    """
    :param condition: equals or notEquals declaration, None for no condition
    :param fields: fields of one run
    :return: if the run meets the condition
    """
    if condition is None:
        return True

    name = condition["field"]
    if "equals" in condition:
        return name in fields and fields[name] == condition["equals"]
    return name not in fields or fields[name] != condition["notEquals"]
