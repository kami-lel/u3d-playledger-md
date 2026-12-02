# Playledger for Unity

Records play sessions of a **Unity** game and saves each one as a **session
`.json`**, which the Python tool of this repository renders into a markdown
report.

Package name: `com.kami-lel.playledger`, namespace: `Playledger`. It needs
Unity 6 and no third-party library.

## Install

**From a local folder** (a clone or a downloaded ZIP of the repository):

1. open **Window > Package Manager**
2. choose **+ > Add package from disk**
3. pick `u3d-recorder/package.json`

**From a Git URL**, once the `v0.1.0` tag is published (needs Git installed and
access to the repository): choose **+ > Add package from git URL** and enter

```text
https://github.com/kami-lel/u3d-playledger-md.git?path=/u3d-recorder#v0.1.0
```

## Use

Declare **what the report shows** once, record **what happened** into a session,
then save both together.

```csharp
using System;
using System.Globalization;
using System.IO;
using Playledger;
using UnityEngine;

public static class ReportExample {
    public static void SaveExample() {
        DateTime start = DateTime.Now;

        // what the report shows
        ReportSpec spec = new ReportSpec("My Game Analytics");
        spec.Summary.RunBars("Final Score vs Run", "score", "Score");
        spec.Run.Heading("Final Score", "score")
            .LineChart("Height vs Time", series: "samples", y: "height")
            .EventTable("coin", "Coin Count", columns: "y");

        // what happened
        Session session = new Session(
            start.ToString(
                "yyyy-MM-dd HH:mm:ss", CultureInfo.InvariantCulture),
            "My Game v1.0");
        session.DefineSeries("samples", "height");
        Run run = session.AddRun();
        run.Sample("samples", 0.0, 0f);
        run.Sample("samples", 2.0, 8.5f);
        run.Event("coin", 1.25, 4f);
        run.Set("score", 120);

        // save both into one file
        string path = Path.Combine(
            Application.persistentDataPath,
            PlayledgerFile.GetFileName(start));
        PlayledgerFile.Save(path, spec, session);
    }
}
```

## Guides

- [Recording guide](../docs/recording-guide.md): sessions, runs, events,
  samples, saving and web download
- [Report API](../docs/report-api.md): every block, format and condition
- [Session format](../schema/session-format.md): the JSON itself
