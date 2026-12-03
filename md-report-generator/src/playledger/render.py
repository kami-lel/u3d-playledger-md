"""
lay out a validated session document as markdown

every renderer returns a list of pieces, each followed by one blank line in
the report; a skipped block returns no piece
"""

from playledger.formats import format_value, is_met
from playledger.mermaid import build_block, build_pie, quote
from playledger.session import PlayledgerError
from playledger.summary import render_summary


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
    pieces.extend(render_summary(report, session["runs"]))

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


def _render_pie(block, run):
    fields = run.get("fields", {})
    slices = []
    for item in block["slices"]:
        if item["field"] not in fields:
            continue

        value = fields[item["field"]]
        if isinstance(value, str):
            raise PlayledgerError(
                'pie slice needs a number in field "{}"'.format(item["field"])
            )
        if value > 0:
            slices.append((item["label"], format_value(value)))

    return [build_pie(block["title"], slices)] if slices else []


def _render_events(block, run):
    rows = run.get("events", {}).get(block["event"], [])
    columns = block.get("columns", [])
    heading = "#### {}: {}".format(block["title"], len(rows))
    if not rows:
        return [heading]

    names = ["#", "Time"] + columns
    table = [_build_table_row(names), "|---" * len(names) + "|"]
    for number, row in enumerate(rows, 1):
        # row is elapsed seconds, then 1 value per column
        if len(row) <= len(columns):
            raise PlayledgerError(
                'event "{}" has a row short of its columns'.format(
                    block["event"]
                )
            )
        cells = [str(number), _format_elapsed(row[0])]
        cells.extend(
            format_value(value, "fixed1")
            for value in row[1 : len(columns) + 1]
        )
        table.append(_build_table_row(cells))

    return [heading, "\n".join(table)]


def _build_table_row(cells):
    return "| {} |".format(" | ".join(cells))


def _format_elapsed(seconds):
    # whole seconds rounded down, hours wrap at a day
    minutes, second = divmod(int(seconds), 60)
    hours, minute = divmod(minutes, 60)
    return "+{:02}:{:02}:{:02}".format(hours % 24, minute, second)


_RUN_RENDERERS = {
    "heading": _render_heading,
    "facts": _render_facts,
    "line": _render_line,
    "pie": _render_pie,
    "events": _render_events,
}
