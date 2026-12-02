"""
lay out a validated session document as markdown

every renderer returns a list of pieces, each followed by one blank line in
the report; a skipped block returns no piece
"""

from playledger.formats import format_value, is_met
from playledger.mermaid import build_block, quote
from playledger.session import PlayledgerError


def render_report(document):
    """
    :param document: validated session document
    :return: whole markdown report
    :raises PlayledgerError: on run data a block cannot print
    """
    report = document["report"]
    session = document["session"]

    pieces = [
        "# {}: Session: {}".format(report["title"], session["title"])
    ]
    if session.get("subtitle"):
        pieces.append(session["subtitle"])

    for number, run in enumerate(session["runs"], 1):
        pieces.append("## Run {}".format(number))
        for block in report["run"]:
            pieces.extend(_RUN_RENDERERS[block["type"]](block, run))

    return "".join(piece + "\n\n" for piece in pieces)


# run blocks  #################################################################
def _render_heading(block, run):
    line = "{} {}".format("#" * block["level"], block["text"])
    if "field" in block:
        fields = run.get("fields", {})
        if block["field"] not in fields:
            return []
        line += ": {}{}".format(
            format_value(fields[block["field"]], block.get("format", "text")),
            block.get("suffix", ""),
        )
    return [line]


def _render_facts(block, run):
    fields = run.get("fields", {})
    lines = [
        "- {}: {}".format(
            item["label"],
            format_value(fields[item["field"]], item.get("format", "text")),
        )
        for item in block["items"]
        if item["field"] in fields and is_met(item.get("when"), fields)
    ]
    return ["\n".join(lines)] if lines else []


def _render_line(block, run):
    series = run.get("series", {}).get(block["series"])
    # a single sample draws no line
    if series is None or len(series["rows"]) < 2:
        return []

    times = _read_column(series, block["x"])
    values = _read_column(series, block["y"])

    y_axis = "y-axis {}".format(quote(block["yLabel"]))
    if "min" in block:
        fields = run.get("fields", {})
        y_axis += " {} --> {}".format(
            _read_bound(block["min"], fields),
            _read_bound(block["max"], fields),
        )

    return [
        build_block(
            "xychart-beta",
            "title {}".format(quote(block["title"])),
            "x-axis {} [{}]".format(quote(block["xLabel"]), times),
            y_axis,
            "line [{}]".format(values),
        )
    ]


def _read_column(series, name):
    if name not in series["columns"]:
        raise PlayledgerError(
            'series has no column "{}"'.format(name)
        )
    index = series["columns"].index(name)
    return ", ".join(
        format_value(row[index], "fixed1") for row in series["rows"]
    )


def _read_bound(bound, fields):
    # a string names the run field holding the number
    if isinstance(bound, str):
        value = fields.get(bound)
        if value is None or isinstance(value, str):
            raise PlayledgerError(
                'axis range needs a number in field "{}"'.format(bound)
            )
        bound = value
    return format_value(bound)


_RUN_RENDERERS = {
    "heading": _render_heading,
    "facts": _render_facts,
    "line": _render_line,
}
