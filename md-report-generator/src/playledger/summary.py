"""
the session summary: charts over the runs which count, optionally split

a counting run is a (number, fields) pair, its number counted within the
whole session
"""

from playledger.formats import format_value, is_met
from playledger.mermaid import build_block, build_pie, quote
from playledger.session import PlayledgerError

DEFAULT_TITLE = "Session Summary"


def render_summary(report, runs):
    """
    :param report: report declaration
    :param runs: every recorded run of the session
    :return: summary pieces, none when no run counts
    :raises PlayledgerError: on run data a block cannot print
    """
    only = report.get("summaryOnly")
    counting = [
        (number, run.get("fields", {}))
        for number, run in enumerate(runs, 1)
        if is_met(only, run.get("fields", {}))
    ]
    if not counting:
        return []

    pieces = ["## {}".format(report.get("summaryTitle", DEFAULT_TITLE))]
    blocks = report.get("summary", [])

    split = report.get("summarySplit")
    values = []
    if split is not None:
        values = _order_values(
            _collect_values(counting, split["field"]), split.get("order", [])
        )

    # 1 value alone needs no grouping
    if len(values) < 2:
        pieces.extend(_render_group(blocks, counting, ""))
        return pieces

    for value in values:
        name = format_value(value)
        group = [
            (number, fields)
            for number, fields in counting
            if split["field"] in fields and fields[split["field"]] == value
        ]
        pieces.append("### {} Runs".format(name))
        pieces.extend(_render_group(blocks, group, " ({})".format(name)))
    return pieces


def _collect_values(counting, field):
    return [fields[field] for _, fields in counting if field in fields]


def _order_values(values, order):
    """:return: distinct values, listed ones first, then by appearance"""
    distinct = list(dict.fromkeys(values))
    # keep the recorded value, not its spelling in order
    listed = [
        value
        for wanted in dict.fromkeys(order)
        for value in distinct
        if value == wanted
    ]
    return listed + [value for value in distinct if value not in listed]


def _render_group(blocks, group, suffix):
    pieces = []
    for block in blocks:
        title = block["title"] + suffix
        chart = _SUMMARY_RENDERERS[block["type"]](block, group, title)
        if chart is not None:
            pieces.append("#### {}".format(title))
            pieces.append(chart)
    return pieces


# summary blocks  #############################################################
def _render_count_pie(block, group, title):
    values = _collect_values(group, block["field"])
    if not values:
        return None

    slices = [
        (format_value(value), values.count(value))
        for value in _order_values(values, block.get("order", []))
    ]
    return build_pie(title, slices)


def _render_run_bars(block, group, title):
    labels = []
    bars = []
    for number, fields in group:
        value = fields.get(block["field"])
        if value is None or isinstance(value, str):
            raise PlayledgerError(
                'run {} needs a number in field "{}"'.format(
                    number, block["field"]
                )
            )
        labels.append(quote(number))
        bars.append(format_value(value))

    return build_block(
        "xychart-beta",
        "title {}".format(quote(title)),
        'x-axis "Run" [{}]'.format(", ".join(labels)),
        "y-axis {}".format(quote(block["yLabel"])),
        "bar [{}]".format(", ".join(bars)),
    )


_SUMMARY_RENDERERS = {
    "countPie": _render_count_pie,
    "runBars": _render_run_bars,
}
