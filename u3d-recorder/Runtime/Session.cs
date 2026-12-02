using System;
using System.Collections.Generic;

namespace Playledger {
    /// <summary>
    /// data of one play session: its heading and runs, in play order
    /// </summary>
    /// <example>
    /// <code>
    /// Session session = new Session("2025-01-02 15:12:33", "My Game v1.0");
    /// session.DefineSeries("samples", "height", "stamina");
    /// Run run = session.AddRun();
    /// run.Set("score", 466);
    /// run.Sample("samples", 0.5, 4.5f, 99f);
    /// </code>
    /// </example>
    public class Session {
        // Public Members  #####################################################
        /// <summary>
        /// second part of the report's main heading
        /// </summary>
        public string Title {
            get;
        }

        /// <summary>
        /// line under the main heading, none when empty
        /// </summary>
        public string Subtitle {
            get;
        }

        /// <returns>every run, in play order</returns>
        public IReadOnlyList<Run> Runs => runs;

        // Public Methods  #####################################################
        /// <summary>
        /// names the value columns of a series, required before any run
        /// samples it. The elapsed time column <c>t</c> is implied and comes
        /// first
        /// </summary>
        public void DefineSeries(string series, params string[] columns) {
            if (string.IsNullOrEmpty(series)) {
                throw new ArgumentException("series needs a name");
            }
            if (columns == null || columns.Length == 0) {
                throw new ArgumentException(
                    "series needs a value column: " + series);
            }

            seriesColumns[series] = (string[])columns.Clone();
        }

        /// <returns>the new run, added after the earlier ones</returns>
        public Run AddRun() {
            Run run = new Run(this);
            runs.Add(run);
            return run;
        }

        // internal methods  ###################################################
        // value columns of a defined series, w/o the time column
        internal string[] GetColumns(string series) {
            if (!seriesColumns.TryGetValue(series, out string[] columns)) {
                throw new ArgumentException("undefined series: " + series);
            }

            return columns;
        }

        // private members  ####################################################
        private readonly List<Run> runs = new List<Run>();
        private readonly Dictionary<string, string[]> seriesColumns =
            new Dictionary<string, string[]>();

        // constructor  ########################################################
        /// <param name="title">second part of the main heading, usually the
        /// session start time</param>
        /// <param name="subtitle">line under the heading, usually the game's
        /// name and version</param>
        public Session(string title, string subtitle = "") {
            Title = title ?? string.Empty;
            Subtitle = subtitle ?? string.Empty;
        }
    }
}
