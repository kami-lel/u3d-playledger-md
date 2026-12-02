# u3d-playledger-md AGENTS

Prescriptive rules for agents working in this project. System knowledge is in
[CONTEXT.md](CONTEXT.md), the overview in [README.md](README.md).

## Layout

- `u3d-recorder/`: the Unity package `com.kami-lel.playledger`
- `md-report-generator/`: the Python package `playledger`, code in
  `src/playledger/`, tests in `tests/`
- `schema/session-format.md`: the contract between the two sides
- `docs/`, `examples/`

## Rules

- No game-specific name in code, tests aside from sample data
- `schema/session-format.md` is the contract: a change to the JSON or to the
  rendered markdown changes the schema, both sides, and `examples/` together
- Python: standard library only
- C#: no third-party library; numbers use the invariant culture
- Work lands on `dev`, never directly on `main`

## Testing

`python -m unittest discover -s md-report-generator/tests`

The Unity package has no standalone test: it compiles inside a host project.
