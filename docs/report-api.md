# Report API

How a Unity game declares **what its report shows**. A `ReportSpec` holds the
declaration; it is saved inside every session file, so the report generator
needs no knowledge of the game. Recording the data is covered by the
[Recording Guide](recording-guide.md).

```csharp
ReportSpec spec = new ReportSpec("My Game Analytics");
```

The report's main heading is `<title>: Session: <session title>`. It is
followed by the session subtitle, the [summary](#summary), then one `## Run <n>`
section per run.

- `spec.Summary`: blocks summing up all runs
- `spec.Run`: blocks printed for every run

Blocks print **in the order declared**, and every method returns its section, so
calls chain. A change of declaration reaches only sessions saved after it.

## Formats

| Format | Prints | `466` | `12.0` | `3.5` | `-0.0` |
| --- | --- | --- | --- | --- | --- |
| `Format.Text` (default) | as is, up to 1 decimal | `466` | `12` | `3.5` | `0` |
| `Format.Fixed1` | exactly 1 decimal | `466.0` | `12.0` | `3.5` | `-0.0` |
| `Format.Signed1` | 1 decimal, signed | `+466.0` | `+12.0` | `+3.5` | `+0.0` |

Text fields print unchanged.

## Conditions

A condition tests a run's field against a text.

| Condition | Met when |
| --- | --- |
| `When.Equals("status", "Lost")` | the run has the field and it holds `Lost` |
| `When.NotEquals("status", "Lost")` | the run lacks the field or it differs |

## Run Blocks

### Heading

`Heading(text, field, format, suffix, level)`: a heading of `level` (default
4). With `field`, it ends in `: <value><suffix>`, and is skipped for a run
lacking that field.

```csharp
spec.Run.Heading("Boss Fight")
    .Heading("Run Duration", "duration", Format.Fixed1, " s");
```

```markdown
#### Boss Fight

#### Run Duration: 12.3 s
```

### Facts

`Fact(label, field, format, when)`: a line `- <label>: <value>`. Facts declared
**one after another form one list**; any other block ends the list. A line is
skipped when the run lacks the field or `when` is not met.

```csharp
spec.Run.Fact("Mode", "mode")
    .Fact("Death Height", "deathHeight", Format.Signed1,
        When.Equals("status", "Lost"));
```

```markdown
- Mode: Easy
- Death Height: +12.0
```

### Line Chart

`LineChart(title, series, y, x, xLabel, yLabel, min, max)`: a Mermaid line of
the series column `y` against `x`.

| Parameter | Default |
| --- | --- |
| `x` | `"t"`, the elapsed seconds |
| `xLabel` | `"Elapsed (s)"` |
| `yLabel` | the value of `y` |
| `min`, `max` | none: the chart scales itself |

`min` and `max` are each a number or the **name of a run field** holding one.
Give both or neither, else it throws `ArgumentException`. The chart is skipped
for a run with under 2 rows of the series.

```csharp
spec.Run.LineChart("Height vs Time", series: "samples", y: "height",
    yLabel: "Height (u)", min: 0, max: "heightMax");
```

### Pie of Fields

`PieOfFields(title, slices)`: a pie whose slices are `(label, field)` pairs of
the run. A slice absent or not above 0 is left out, and a pie with no slice is
skipped.

```csharp
spec.Run.PieOfFields("Score Split",
    ("Height", "heightScore"),
    ("Coin", "coinScore"));
```

### Event Table

`EventTable(eventName, title, columns)`: a heading `#### <title>: <count>`, then
a table of when each event happened, as `+hh:mm:ss`. The heading prints even
when the count is 0. `columns` names the event's values by position: none, one
name, or an array. Each prints with 1 decimal.

```csharp
spec.Run.EventTable("pause", "Pause")
    .EventTable("coin", "Coin Count", columns: "y")
    .EventTable("hit", "Hits", columns: new[] { "y", "health" });
```

```markdown
#### Coin Count: 2

| # | Time | y |
|---|---|---|
| 1 | +00:00:12 | 40.1 |
| 2 | +00:01:05 | 57.0 |
```

## Summary

The summary prints once, ahead of the runs, under `## Session Summary`.

### Heading, Filter and Split

| Method | Effect |
| --- | --- |
| `Titled(title)` | replaces the summary heading |
| `Only(field, value)` | counts only runs whose field holds the value |
| `Only(condition)` | counts only runs meeting the condition |
| `SplitBy(field, order)` | repeats the blocks per value of the field |

A later `Only` replaces the earlier one. With no counting run, the whole summary
is skipped.

The split applies only when the counted runs hold **2 or more values** of the
field. Each group is headed `### <value> Runs` and its block titles end in
` (<value>)`. Values in `order` come first, then others by first appearance.
Runs lacking the field belong to no group.

```csharp
spec.Summary.Titled("Lost Runs")
    .Only("status", "Lost")
    .SplitBy("mode", "Easy", "Hard");
```

### Count Pie

`CountPie(title, field, order)`: a pie counting runs by the value of the field.
Values in `order` come first, a value with no run is left out.

```csharp
spec.Summary.CountPie("Death Causes", "deathCause", "Fall", "Trap");
```

### Run Bars

`RunBars(title, field, yLabel)`: one bar per run, labelled by its number in the
whole session. **Every counted run must have the field**, else the report
generator reports an error.

```csharp
spec.Summary.RunBars("Final Score vs Run", "score", "Score");
```

The exact output of each block is set by the
[session format](../schema/session-format.md).
