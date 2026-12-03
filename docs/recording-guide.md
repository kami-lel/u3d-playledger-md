# Recording Guide

How a Unity game records play sessions with `com.kami-lel.playledger` and gets
them out as **session `.json`** files. Install it as described in the
[package readme](../u3d-recorder/README.md). What the report *shows* is
covered by the [Report API](report-api.md).

All types live in the namespace `Playledger`.

## Session

A **session** is one report: a heading and its runs, in play order. A game
usually keeps one per launch.

```csharp
Session session = new Session("2025-01-02 15:12:33", "My Game v1.0");
```

- the title ends the report's main heading
- the subtitle is the line under it, left out when empty

## Runs

`AddRun` appends a run. Its **fields** are the named values the report reads:
text, integers or decimals. Setting a name again replaces its value.

```csharp
Run run = session.AddRun();
run.Set("mode", "Easy");
run.Set("score", 466);
run.Set("deathHeight", 12.5f);
```

**Decimals are written with 1 decimal**, integers as they are.

Text that needs game knowledge is composed by the game and set as a text field:

```csharp
int coins = 3;
run.Set("coinScore", "100 * " + coins + " = " + 100 * coins);
```

## Events

An **event** is something that happened at a moment of the run. Give its name,
the seconds since the run started, then any values.

```csharp
run.Event("coin", 12.34, 40.1f);
run.Event("pause", 20.0);
```

- values are matched **by position** to the columns of the event's table, extra
  values are ignored by the report
- elapsed seconds of an event are **cut to 0.1 s**, never rounded up
- record events in the order they happened: the table keeps that order

## Samples

A **series** is a value sampled over the run, drawn as a line chart. Name its
value columns on the session first, the time column `t` is implied.

```csharp
session.DefineSeries("samples", "height", "stamina");
run.Sample("samples", 0.0, 0f, 100f);
run.Sample("samples", 2.0, 8.5f, 92f);
```

- each row takes **one value per column**, else `Sample` throws
  `ArgumentException`, as it does for an undefined series
- **sample at a regular interval**: the chart spaces its points evenly
- a chart needs at least 2 rows

## Saving

`PlayledgerFile.GetFileName` names the file after the **session start**, so a
game never types the name.

| Call | Name |
| --- | --- |
| `GetFileName(start)` | `u3d-playledger-md-session-<yyyy-MM-dd_HH_mm_ss>.json` |
| `GetFileName(start, isMock: true)` | the same, ending `-mock.json` |

`Save` writes the whole session, replacing the file and making its folder when
missing. It returns `false` and logs a warning on failure.

```csharp
string path = Path.Combine(
    Application.persistentDataPath,
    PlayledgerFile.GetFileName(start));
bool isSaved = PlayledgerFile.Save(path, spec, session);
```

Save again after each change worth keeping: every save is a complete file. A
run still being played is saved as it stands, so set its duration and other
closing fields before saving.

## Web Download

A web build cannot hand the player a file from disk. `Download` gives the
session to the **browser** instead, and returns `false` anywhere but a WebGL
player, so fall back to `Save`:

```csharp
string name = PlayledgerFile.GetFileName(start);
if (!PlayledgerFile.Download(name, spec, session)) {
    PlayledgerFile.Save(
        Path.Combine(Application.persistentDataPath, name), spec, session);
}
```

Browsers may block a download which no key press or click started.

## Without Files

`PlayledgerJson.Build(spec, session)` returns the file's content as a string,
for a game that sends or stores it by its own means.

```csharp
string json = PlayledgerJson.Build(spec, session);
```

It throws `ArgumentException` when a number is `NaN` or infinite.

## Render

Turn the file into markdown with the
[report generator](report-generator-guide.md).
