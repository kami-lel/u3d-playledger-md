"""
lay out a validated session document as markdown

every renderer returns a list of pieces, each followed by one blank line in
the report; a skipped block returns no piece
"""

from playledger.formats import format_value, is_met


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


_RUN_RENDERERS = {
    "heading": _render_heading,
    "facts": _render_facts,
}
