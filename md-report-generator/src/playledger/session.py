"""load and validate a session file, see schema/session-format.md"""

import json

FORMAT_VERSION = 1

VALUE_FORMATS = ("text", "fixed1", "signed1")


class PlayledgerError(Exception):
    """session file which cannot be read or rendered"""


def load_session(path):
    """
    read and validate one session file

    :param path: session .json file
    :return: whole parsed document
    :raises PlayledgerError: naming the file and what is wrong w/ it
    """
    try:
        try:
            # tolerate a byte order mark left by an editor
            with open(path, encoding="utf-8-sig") as file:
                text = file.read()
        except OSError as e:
            raise PlayledgerError("cannot read: {}".format(e.strerror)) from e
        except UnicodeDecodeError as e:
            raise PlayledgerError("not UTF-8 text") from e

        return parse_session(text)
    except PlayledgerError as e:
        raise PlayledgerError("{}: {}".format(path, e)) from e


def parse_session(text):
    """
    parse and validate the text of a session file

    :return: whole parsed document
    :raises PlayledgerError: on bad JSON, newer format or broken structure
    """
    try:
        document = json.loads(text, parse_constant=_reject_constant)
    except ValueError as e:
        raise PlayledgerError("not valid JSON: {}".format(e)) from e

    if not isinstance(document, dict):
        raise PlayledgerError("not a session: top level must be an object")

    # version first: a newer format may break any later check
    _check_version(document)
    _check_report(_require(document, "report", dict, ""))
    _check_session(_require(document, "session", dict, ""))
    return document


# version  ####################################################################
def _reject_constant(name):
    # NaN & Infinity are Python extensions, not JSON
    raise ValueError("{} is not a JSON value".format(name))


def _check_version(document):
    if "playledger" not in document:
        raise PlayledgerError("playledger is missing")

    version = document["playledger"]
    if not _is_integer(version):
        raise PlayledgerError("playledger must be an integer")
    if version > FORMAT_VERSION:
        raise PlayledgerError(
            "format version {} is newer than {}, update playledger".format(
                version, FORMAT_VERSION
            )
        )
    if version < FORMAT_VERSION:
        raise PlayledgerError("unknown format version {}".format(version))


# value kinds  ################################################################
_KIND_NAMES = {dict: "an object", list: "an array", str: "a string"}


def _is_integer(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _is_number(value):
    return _is_integer(value) or isinstance(value, float)


def _is_scalar(value):
    return _is_number(value) or isinstance(value, str)


def _expect(value, kind, where):
    if not isinstance(value, kind):
        raise PlayledgerError(
            "{} must be {}".format(where, _KIND_NAMES[kind])
        )
    return value


def _join(where, key):
    return "{}.{}".format(where, key) if where else key


def _require(owner, key, kind, where):
    if key not in owner:
        raise PlayledgerError("{} is missing".format(_join(where, key)))
    return _expect(owner[key], kind, _join(where, key))


def _allow(owner, key, kind, where):
    # optional key: absent reads as an empty value
    if key not in owner:
        return kind()
    return _expect(owner[key], kind, _join(where, key))


def _require_strings(owner, keys, where):
    for key in keys:
        _require(owner, key, str, where)


def _check_strings(values, where):
    for i, value in enumerate(values):
        _expect(value, str, "{}[{}]".format(where, i))


def _check_scalar(value, where):
    if not _is_scalar(value):
        raise PlayledgerError("{} must be a string or number".format(where))


# report declaration  #########################################################
def _check_report(report):
    _require(report, "title", str, "report")
    _allow(report, "summaryTitle", str, "report")

    if "summaryOnly" in report:
        _check_condition(report["summaryOnly"], "report.summaryOnly")

    if "summarySplit" in report:
        split = _require(report, "summarySplit", dict, "report")
        _require(split, "field", str, "report.summarySplit")
        _check_order(split, "report.summarySplit")

    _check_blocks(
        _allow(report, "summary", list, "report"),
        _SUMMARY_CHECKS,
        "report.summary",
    )
    _check_blocks(
        _require(report, "run", list, "report"), _RUN_CHECKS, "report.run"
    )


def _check_condition(condition, where):
    _expect(condition, dict, where)
    _require(condition, "field", str, where)

    if ("equals" in condition) == ("notEquals" in condition):
        raise PlayledgerError(
            "{} needs exactly one of equals, notEquals".format(where)
        )
    key = "equals" if "equals" in condition else "notEquals"
    _check_scalar(condition[key], _join(where, key))


def _check_order(owner, where):
    for i, value in enumerate(_allow(owner, "order", list, where)):
        _check_scalar(value, "{}.order[{}]".format(where, i))


def _check_format(owner, where):
    if "format" in owner and owner["format"] not in VALUE_FORMATS:
        raise PlayledgerError(
            "{}.format must be one of {}".format(
                where, ", ".join(VALUE_FORMATS)
            )
        )


def _check_blocks(blocks, checks, where):
    for i, block in enumerate(blocks):
        place = "{}[{}]".format(where, i)
        _expect(block, dict, place)
        kind = _require(block, "type", str, place)
        if kind not in checks:
            raise PlayledgerError(
                '{}: unknown block type "{}"'.format(place, kind)
            )
        checks[kind](block, place)


def _check_heading(block, where):
    level = block.get("level")
    if not _is_integer(level) or not 1 <= level <= 6:
        raise PlayledgerError("{}.level must be 1 to 6".format(where))
    _require(block, "text", str, where)
    _allow(block, "field", str, where)
    _allow(block, "suffix", str, where)
    _check_format(block, where)


def _check_facts(block, where):
    for i, item in enumerate(_require(block, "items", list, where)):
        place = "{}.items[{}]".format(where, i)
        _expect(item, dict, place)
        _require_strings(item, ("label", "field"), place)
        _check_format(item, place)
        if "when" in item:
            _check_condition(item["when"], _join(place, "when"))


def _check_line(block, where):
    _require_strings(
        block, ("title", "series", "x", "y", "xLabel", "yLabel"), where
    )
    if ("min" in block) != ("max" in block):
        raise PlayledgerError("{} needs both min and max".format(where))
    for key in ("min", "max"):
        if key in block:
            _check_scalar(block[key], _join(where, key))


def _check_pie(block, where):
    _require(block, "title", str, where)
    for i, item in enumerate(_require(block, "slices", list, where)):
        place = "{}.slices[{}]".format(where, i)
        _expect(item, dict, place)
        _require_strings(item, ("label", "field"), place)


def _check_events(block, where):
    _require_strings(block, ("event", "title"), where)
    _check_strings(
        _allow(block, "columns", list, where), _join(where, "columns")
    )


def _check_count_pie(block, where):
    _require_strings(block, ("title", "field"), where)
    _check_order(block, where)


def _check_run_bars(block, where):
    _require_strings(block, ("title", "yLabel", "field"), where)


_RUN_CHECKS = {
    "heading": _check_heading,
    "facts": _check_facts,
    "line": _check_line,
    "pie": _check_pie,
    "events": _check_events,
}

_SUMMARY_CHECKS = {
    "countPie": _check_count_pie,
    "runBars": _check_run_bars,
}


# recorded data  ##############################################################
def _check_session(session):
    _require(session, "title", str, "session")
    _allow(session, "subtitle", str, "session")

    for i, run in enumerate(_require(session, "runs", list, "session")):
        _check_run(run, "session.runs[{}]".format(i))


def _check_run(run, where):
    _expect(run, dict, where)

    for name, value in _allow(run, "fields", dict, where).items():
        _check_scalar(value, "{}.fields.{}".format(where, name))

    for name, series in _allow(run, "series", dict, where).items():
        place = "{}.series.{}".format(where, name)
        _expect(series, dict, place)
        columns = _require(series, "columns", list, place)
        _check_strings(columns, _join(place, "columns"))
        _check_rows(
            _require(series, "rows", list, place),
            _join(place, "rows"),
            len(columns),
        )

    for name, rows in _allow(run, "events", dict, where).items():
        place = "{}.events.{}".format(where, name)
        _check_rows(_expect(rows, list, place), place, 1)


def _check_rows(rows, where, min_width):
    for i, row in enumerate(rows):
        place = "{}[{}]".format(where, i)
        _expect(row, list, place)
        if len(row) < min_width or not all(_is_number(v) for v in row):
            raise PlayledgerError(
                "{} must hold {} or more numbers".format(place, min_width)
            )
