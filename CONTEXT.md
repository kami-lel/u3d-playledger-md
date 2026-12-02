# u3d-playledger-md CONTEXT

Descriptive knowledge of the system. Rules are in [AGENTS.md](AGENTS.md).

## Pipeline

1. A Unity game declares a report and records a session through the C# package
2. The package writes one session `.json`: the report declaration plus the data
3. The Python tool renders that file into a `.md` report beside it

Each session carries its own declaration, so a later heading change does not
reach old session files.

## Split of Duties

- C# rounds every number to what the report prints, and composes any text that
  needs game knowledge
- Python only lays out: headings, lists, Mermaid charts, tables

The format is defined in [session-format.md](schema/session-format.md).
