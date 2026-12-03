# u3d-playledger-md

Record play sessions in a **Unity** game as JSON, then render them into
**Markdown** reports with **Python**.

The game declares what its report shows (headings, facts, charts, tables)
through a C# API. The session file carries that declaration together with the
data, so the renderer needs no knowledge of any one game.

## Getting Started

You need Unity 6, Python 3.8 or newer, and a clone or an unpacked ZIP of this
repository.

### 1. Install the Unity Package

In Unity, open **Window > Package Manager**, choose **+ > Add package from
disk**, and pick `u3d-recorder/package.json`.

The Git URL of a release tag works too (needs Git and access to the
repository), under **+ > Add package from git URL**:

```text
https://github.com/kami-lel/u3d-playledger-md.git?path=/u3d-recorder#v1.0.0
```

### 2. Install the Report Generator

From the root of the repository:

```bash
python -m pip install ./md-report-generator
```

It also installs without a clone:

```bash
python -m pip install "git+https://github.com/kami-lel/u3d-playledger-md.git@v1.0.0#subdirectory=md-report-generator"
```

### 3. Record a Session

Declare the report once, record into a session, then save both:

```csharp
using Playledger;

ReportSpec spec = new ReportSpec("My Game Analytics");
spec.Run.Heading("Final Score", "score");

Session session = new Session("2025-01-02 15:12:33", "My Game v1.0");
session.AddRun().Set("score", 120);

PlayledgerFile.Save(path, spec, session);
```

`path` is yours to choose; name the file with `PlayledgerFile.GetFileName`.
A complete example is in the [package readme](u3d-recorder/README.md#use).

### 4. Render the Report

```bash
playledger <file.json | folder>
```

The `.md` report lands beside its session. To try it without a game:

```bash
playledger examples/u3d-playledger-md-session-2025-01-02_15_12_33.json -o reports
```

If `playledger` is not found, run `python -m playledger` in its place.

## Documentation

| Document | Covers |
| --- | --- |
| [Recording guide](docs/recording-guide.md) | sessions, runs, events, samples, saving, web download |
| [Report API](docs/report-api.md) | every block, format, and condition |
| [Report generator guide](docs/report-generator-guide.md) | command line, output, errors |
| [Package readme](u3d-recorder/README.md) | the Unity package |
| [Session format](schema/session-format.md) | the JSON and its rendered markdown |
| [Sample session](examples/u3d-playledger-md-session-2025-01-02_15_12_33.json) and [its report](examples/u3d-playledger-md-session-2025-01-02_15_12_33.md) | every block type |
| [Changelog](CHANGELOG.md) | what each release holds |
| [Agent rules](AGENTS.md) | conventions and the test command |
| [Context](CONTEXT.md) | how the two sides split the work |

## Layout

| Path | Holds |
| --- | --- |
| `u3d-recorder/` | Unity package (C#): records play sessions |
| `md-report-generator/` | Python tool: turns sessions into `.md` reports |
| `schema/` | the session format both sides follow |
| `docs/` | how to use both sides |
| `examples/` | a sample session and its rendered report |
