"""
command line: playledger <file.json | folder> [-o <folder>]

exit status: 0 all rendered, 1 any file failed, 2 bad usage
"""

import argparse
import os
import sys

from playledger.render import render_report
from playledger.session import PlayledgerError, load_session

PROGRAM = "playledger"


def main(arguments=None):
    """
    :param arguments: command line past the program name, None to read it
    :return: exit status
    """
    options = _build_parser().parse_args(arguments)
    try:
        paths = _find_sessions(options.input)
    except PlayledgerError as e:
        _print_error(e)
        return 1

    status = 0
    for path in paths:
        # 1 bad file does not stop the others
        try:
            print("wrote {}".format(render_file(path, options.output)))
        except PlayledgerError as e:
            _print_error(e)
            status = 1
    return status


def render_file(path, folder=None):
    """
    render one session file into a report of the same name

    :param path: session .json file
    :param folder: where to write, None for beside the session
    :return: path of the written report
    :raises PlayledgerError: naming the file and what went wrong
    """
    document = load_session(path)
    try:
        # encode before opening, so a failure leaves no partial report
        data = render_report(document).encode("utf-8")
    except PlayledgerError as e:
        raise PlayledgerError("{}: {}".format(path, e)) from e
    except UnicodeEncodeError as e:
        raise PlayledgerError(
            "{}: holds a character UTF-8 cannot write".format(path)
        ) from e

    name = os.path.splitext(os.path.basename(path))[0] + ".md"
    parent = os.path.dirname(path) if folder is None else folder
    target = os.path.join(parent, name)
    if os.path.normcase(os.path.abspath(target)) == os.path.normcase(
        os.path.abspath(path)
    ):
        raise PlayledgerError(
            "{}: the report would overwrite its session".format(path)
        )

    try:
        if folder is not None:
            os.makedirs(folder, exist_ok=True)
        with open(target, "wb") as file:
            file.write(data)
    except OSError as e:
        raise PlayledgerError(
            "{}: cannot write: {}".format(target, e.strerror)
        ) from e

    return target


# private  ####################################################################
def _build_parser():
    parser = argparse.ArgumentParser(
        prog=PROGRAM,
        description="Render session .json files into Markdown reports.",
    )
    parser.add_argument(
        "input", help="session .json file, or folder of such files"
    )
    parser.add_argument(
        "-o",
        "--output",
        metavar="FOLDER",
        help="write reports here instead of beside each session",
    )
    return parser


def _find_sessions(target):
    # a missing path counts as a file, so loading reports it
    if not os.path.isdir(target):
        return [target]

    try:
        names = sorted(os.listdir(target))
    except OSError as e:
        raise PlayledgerError(
            "{}: cannot read: {}".format(target, e.strerror)
        ) from e

    paths = [
        os.path.join(target, name)
        for name in names
        if name.lower().endswith(".json")
        and os.path.isfile(os.path.join(target, name))
    ]
    if not paths:
        raise PlayledgerError("{}: holds no .json file".format(target))
    return paths


def _print_error(error):
    print("{}: {}".format(PROGRAM, error), file=sys.stderr)
