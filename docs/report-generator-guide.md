# Report Generator Guide

`playledger` turns session `.json` files, recorded by the Unity package, into
**Markdown** reports.

## Install

Needs **Python 3.8** or newer; the tool uses the standard library only. From
the root of a clone or an unpacked ZIP:

```bash
python -m pip install ./md-report-generator
```

Installing builds the package, for which `pip` may download `setuptools`.

## Command Line

```text
playledger <file.json | folder> [-o <folder>]
```

| Argument | Meaning |
| --- | --- |
| `<file.json>` | render this one session |
| `<folder>` | render every `.json` directly in it, subfolders left alone |
| `-o`, `--output <folder>` | write reports there, creating it if needed |
| `-h`, `--help` | show the usage |

Render the sample session into a `reports` folder:

```bash
playledger examples/u3d-playledger-md-session-2025-01-02_15_12_33.json -o reports
```

Render every session in a folder:

```bash
playledger examples -o reports
```

Without `-o`, each report is written beside its session:

```bash
playledger examples
```

If the `playledger` command is not found, its scripts folder is not on `PATH`;
run the same thing as a module instead:

```bash
python -m playledger examples -o reports
```

## Output

- a report takes the name of its session, ending `.md`
- an existing report of that name is **overwritten**
- reports are UTF-8 with `\n` line endings
- one `wrote <path>` line is printed per report
- charts are [Mermaid](https://mermaid.js.org/) code blocks: read the report in
  a viewer which draws them, such as GitHub

What a report contains is declared by the game inside each session file, so
changing the declaration does not change reports of older sessions. The exact
layout is defined in [session-format.md](../schema/session-format.md); a
[sample report](../examples/u3d-playledger-md-session-2025-01-02_15_12_33.md)
shows every block.

## Errors

Each failure prints one `playledger: <file>: <reason>` line to standard error.
A failed session writes no report, and the other files of a folder are still
rendered.

| Reason | Meaning |
| --- | --- |
| `cannot read: ...` | the file is missing or not readable |
| `not UTF-8 text`, `not valid JSON: ...` | the file is damaged or not a session |
| `playledger is missing` | JSON which is not a session |
| `format version <n> is newer than 1, update playledger` | recorded by a newer package: install a newer tool |
| `<key> is missing`, `<key> must be ...` | the session breaks the format |
| `unknown block type "<type>"` | the report declares a block this tool lacks |
| `run <n> needs a number in field "<name>"` | a bar chart's run lacks its value |
| `holds no .json file` | the given folder has nothing to render |
| `the report would overwrite its session` | the input already ends `.md` |
| `cannot write: ...` | the report or output folder cannot be written |

| Exit status | Meaning |
| --- | --- |
| `0` | every session rendered |
| `1` | at least one failed |
| `2` | wrong command line |
