# u3d-playledger-md

Record play sessions in a **Unity** game as JSON, then render them into
**Markdown** reports with **Python**.

The game declares what its report shows (headings, facts, charts, tables)
through a C# API. The session file carries that declaration together with the
data, so the renderer needs no knowledge of any one game.

## Layout

| Path | Holds |
| --- | --- |
| `u3d-recorder/` | Unity package (C#): records play sessions |
| `md-report-generator/` | Python tool: turns sessions into `.md` reports |
| `schema/` | the session format both sides follow |
| `docs/` | how to use both sides |
| `examples/` | a sample session and its rendered report |
