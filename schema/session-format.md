# Session Format, Version 1

The contract between the two sides: the C# package **writes** it, the Python
tool **reads** it and renders markdown.

## File Names

| File | Name |
| --- | --- |
| session | `u3d-playledger-md-session-<yyyy-MM-dd_HH_mm_ss>.json` |
| mock session | `u3d-playledger-md-session-<yyyy-MM-dd_HH_mm_ss>-mock.json` |
| report | same name as its session, ending `.md` |

The time is the session start, on a 24-hour clock. Files are UTF-8 without a
byte order mark.

## Top Level

```json
{
  "playledger": 1,
  "report": {
    "title": "My Game Analytics",
    "summaryTitle": "Session Summary",
    "summaryOnly": {"field": "status", "equals": "Lost"},
    "summarySplit": {"field": "mode", "order": ["Full", "Hardcore"]},
    "summary": [],
    "run": []
  },
  "session": {
    "title": "2025-01-02 15:12:33",
    "subtitle": "My Game v1.0",
    "runs": [
      {
        "fields": {"mode": "Full", "score": 466},
        "series": {
          "samples": {"columns": ["t", "height"], "rows": [[0.0, 0.0]]}
        },
        "events": {"banana": [[12.3, 40.1]]}
      }
    ]
  }
}
```

| Key | Required | Meaning |
| --- | --- | --- |
| `playledger` | yes | format version, the integer `1` |
| `report.title` | yes | first part of the report's main heading |
| `report.summaryTitle` | no | summary heading, default `Session Summary` |
| `report.summaryOnly` | no | [condition](#conditions) a run meets to count |
| `report.summarySplit` | no | field the summary is split by |
| `report.summary` | no | [summary blocks](#summary-blocks) |
| `report.run` | yes | [run blocks](#run-blocks), applied to every run |
| `session.title` | yes | second part of the main heading |
| `session.subtitle` | no | line under the heading, omitted when empty |
| `session.runs` | yes | runs in play order, may be empty |

Each run has `fields`, `series` and `events`, each an object that may be empty
or absent.

- `fields`: name to string or number
- `series`: name to `{"columns": [names], "rows": [[numbers]]}`
- `events`: name to a list of rows `[elapsedSeconds, value, ...]`

## Values and Formats

The **writer** rounds every number to what the report prints and composes any
text that needs game knowledge. The reader only lays out.

- A number with a decimal point is a float, without one an integer
- `-0.0` is kept as written
- Elapsed seconds of **events** are truncated to 0.1 s, never rounded up

| Format | Output | `466` | `12.0` | `3.5` | `-0.0` |
| --- | --- | --- | --- | --- | --- |
| `text` (default) | string or integer as is; float with up to 1 decimal, a trailing `.0` dropped, `-0` printed as `0` | `466` | `12` | `3.5` | `0` |
| `fixed1` | exactly 1 decimal | `466.0` | `12.0` | `3.5` | `-0.0` |
| `signed1` | 1 decimal with a sign; anything that prints as zero is `+0.0` | `+466.0` | `+12.0` | `+3.5` | `+0.0` |

## Conditions

`{"field": "status", "equals": "Lost"}` or
`{"field": "status", "notEquals": "Lost"}`. When the run lacks the field,
`equals` is false and `notEquals` is true.

## Document Layout

All line endings are `\n`. Every piece below is followed by **one blank line**,
so the file ends with a blank line.

1. `# <report.title>: Session: <session.title>`
2. `<session.subtitle>`, when not empty
3. the [summary](#summary), when any run counts
4. for each run, numbered from 1: `## Run <n>`, then every run block in order

A block that is skipped prints nothing, not even its blank line.

## Run Blocks

Every block is an object with a `type`. An unknown `type` is an error.

### `heading`

```json
{"type": "heading", "level": 4, "text": "Run Duration",
 "field": "duration", "format": "fixed1", "suffix": " s"}
```

Prints `#### Run Duration: 12.3 s`: `level` many `#`, a space, `text`, then,
when `field` is given, `: `, the formatted value and `suffix`. `field`,
`format` and `suffix` are optional. Skipped when `field` is given but the run
lacks it.

### `facts`

```json
{"type": "facts", "items": [
  {"label": "Mode", "field": "mode"},
  {"label": "Death Height", "field": "deathHeight", "format": "signed1",
   "when": {"field": "status", "equals": "Lost"}}
]}
```

One line per item, `- <label>: <value>`, with no blank line between items. An
item is skipped when the run lacks its field or `when` is false. The block is
skipped when every item is.

### `line`

```json
{"type": "line", "title": "Height vs Time", "series": "samples",
 "x": "t", "y": "height", "xLabel": "Elapsed (s)", "yLabel": "Height (u)",
 "min": "heightMin", "max": "heightMax"}
```

````markdown
```mermaid
xychart-beta
    title "Height vs Time"
    x-axis "Elapsed (s)" [0.0, 0.5]
    y-axis "Height (u)" 0 --> 13
    line [0.0, 12.3]
```
````

- `x` and `y` name columns of the series; both print as `fixed1`, joined by
  `, `
- `min` and `max` are each a number, or the name of a run field holding one;
  both print as `text`. Give both or neither: without them the line is
  `    y-axis "Height (u)"`
- skipped when the series is absent or has fewer than 2 rows

### `pie`

```json
{"type": "pie", "title": "Score Split", "slices": [
  {"label": "Height", "field": "heightScore"},
  {"label": "Banana", "field": "bananaScore"}
]}
```

````markdown
```mermaid
pie showData
    title Score Split
    "Height" : 400
    "Banana" : 30
```
````

Slices print in the listed order, values as `text`. A slice whose field is
absent or not above 0 is left out. The block is skipped with no slice left.
It has no markdown heading.

### `events`

```json
{"type": "events", "event": "banana", "title": "Banana Count",
 "columns": ["y"]}
```

````markdown
#### Banana Count: 2

| # | Time | y |
|---|---|---|
| 1 | +00:00:12 | 40.1 |
| 2 | +00:01:05 | 57.0 |
````

- the heading is always printed, with the number of rows; an absent event
  counts 0
- with 0 rows only the heading is printed
- `Time` is the first value of a row as `+hh:mm:ss`, whole seconds, rounded
  down, hours modulo 24
- `columns` (default none) names the values after the elapsed time, by
  position; each prints as `fixed1`. Extra values in a row are ignored. With no
  column the table is `| # | Time |` over `|---|---|`

## Summary

A run counts when it meets `summaryOnly`; without that key every run counts.
With no counting run the summary, heading included, is skipped.

The summary starts with `## <summaryTitle>` and a blank line.

**Split.** When `summarySplit` is given and the counting runs hold 2 or more
distinct values of its `field`, all summary blocks repeat once per value:

- values listed in `order` come first, in that order, then any others in order
  of first appearance
- each group starts with `### <value> Runs` and a blank line
- each block title in the group gets the suffix ` (<value>)`
- runs lacking the field belong to no group

Otherwise the blocks print once, with no `###` heading and no suffix.

## Summary Blocks

Both block types print `#### <title>`, a blank line, then a chart.

### `countPie`

```json
{"type": "countPie", "title": "Death Causes", "field": "deathCause",
 "order": ["Unknown", "Great Cobra", "Branch", "Web"]}
```

````markdown
#### Death Causes (Full)

```mermaid
pie showData
    title Death Causes (Full)
    "Great Cobra" : 2
```
````

Counts the runs of the group by the value of `field`. Values listed in `order`
(default none) come first, then others by first appearance; a value with no run
is left out. Runs lacking the field are not counted. Skipped when nothing is
counted.

### `runBars`

```json
{"type": "runBars", "title": "Final Score vs Run", "yLabel": "Score",
 "field": "score"}
```

````markdown
#### Final Score vs Run (Full)

```mermaid
xychart-beta
    title "Final Score vs Run (Full)"
    x-axis "Run" ["1", "3"]
    y-axis "Score"
    bar [466, 12.5]
```
````

One bar per run of the group, in play order. The x labels are the run numbers
within the **whole session**; values print as `text`. A run of the group that
lacks the field is an error.

## Errors

A reader rejects, with a message naming the file: text that is not JSON, a
missing or non-integer `playledger`, a version newer than it knows, a missing
required key, and an unknown block type.
