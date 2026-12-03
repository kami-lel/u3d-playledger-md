"""Mermaid code blocks"""


def quote(text):
    """:return: text wrapped in double quotes"""
    return '"{}"'.format(text)


def build_block(kind, *lines):
    """
    :param kind: first line of the diagram, naming its type
    :param lines: further lines, indented under it
    :return: fenced mermaid code block
    """
    body = "".join("    {}\n".format(line) for line in lines)
    return "```mermaid\n{}\n{}```".format(kind, body)


def build_pie(title, slices):
    """
    :param title: title of the chart
    :param slices: (label, formatted value) pairs in print order
    :return: pie chart showing each value
    """
    lines = ["{} : {}".format(quote(label), value) for label, value in slices]
    return build_block("pie showData", "title {}".format(title), *lines)
