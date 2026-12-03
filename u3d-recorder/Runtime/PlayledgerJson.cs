using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;

namespace Playledger {
    /// <summary>
    /// writes a report declaration and a session as the session JSON the
    /// report generator reads. Numbers are rounded here to what the report
    /// prints, in the invariant culture
    /// </summary>
    /// <example>
    /// <code>
    /// string json = PlayledgerJson.Build(spec, session);
    /// </code>
    /// </example>
    public static class PlayledgerJson {
        // Public Members  #####################################################
        /// <summary>
        /// version of the session format written
        /// </summary>
        public const int FORMAT_VERSION = 1;

        // Public Methods  #####################################################
        /// <returns>whole content of a session file</returns>
        /// <exception cref="ArgumentException">a number is NaN or infinite
        /// </exception>
        public static string Build(ReportSpec spec, Session session) {
            if (spec == null) {
                throw new ArgumentNullException(nameof(spec));
            }
            if (session == null) {
                throw new ArgumentNullException(nameof(session));
            }

            StringBuilder sb = new StringBuilder();
            sb.Append("{\n\"playledger\": ").Append(FORMAT_VERSION);
            sb.Append(",\n\"report\": ");
            AppendValue(sb, BuildReport(spec));
            sb.Append(",\n\"session\": {\"title\": ");
            AppendString(sb, session.Title);
            sb.Append(", \"subtitle\": ");
            AppendString(sb, session.Subtitle);
            sb.Append(", \"runs\": [");
            // one run per line, so a session file stays readable
            for (int i = 0; i < session.Runs.Count; i++) {
                sb.Append(i == 0 ? "\n" : ",\n");
                AppendRun(sb, session.Runs[i]);
            }
            sb.Append("\n]}\n}\n");

            return sb.ToString();
        }

        // private methods  ####################################################
        private static ReportNode BuildReport(ReportSpec spec) {
            ReportNode report = new ReportNode().Add("title", spec.Title);
            spec.Summary.WriteTo(report);
            report.Add("run", spec.Run.Blocks);

            return report;
        }

        private static void AppendRun(StringBuilder sb, Run run) {
            sb.Append("{\"fields\": {");
            for (int i = 0; i < run.Fields.Keys.Count; i++) {
                string name = run.Fields.Keys[i];
                AppendKey(sb, name, i);
                AppendValue(sb, run.Fields[name]);
            }

            sb.Append("}, \"series\": {");
            for (int i = 0; i < run.Samples.Keys.Count; i++) {
                string name = run.Samples.Keys[i];
                AppendKey(sb, name, i);
                sb.Append("{\"columns\": [\"t\"");
                foreach (var column in run.GetColumns(name)) {
                    sb.Append(", ");
                    AppendString(sb, column);
                }
                sb.Append("], \"rows\": ");
                AppendRows(sb, run.Samples[name], false);
                sb.Append('}');
            }

            sb.Append("}, \"events\": {");
            for (int i = 0; i < run.Events.Keys.Count; i++) {
                string name = run.Events.Keys[i];
                AppendKey(sb, name, i);
                AppendRows(sb, run.Events[name], true);
            }
            sb.Append("}}");
        }

        // rows of [elapsed, values...]
        // isTruncated: whether elapsed is cut to 0.1 s instead of rounded, so
        // a time never reads later than it happened
        private static void AppendRows(
            StringBuilder sb,
            List<Run.Row> rows,
            bool isTruncated
        ) {
            sb.Append('[');
            for (int i = 0; i < rows.Count; i++) {
                sb.Append(i == 0 ? "[" : ", [");
                AppendNumber(
                    sb,
                    isTruncated
                        ? TruncateToTenth(rows[i].ElapsedS)
                        : rows[i].ElapsedS
                );
                foreach (var value in rows[i].Values) {
                    sb.Append(", ");
                    AppendNumber(sb, value);
                }
                sb.Append(']');
            }
            sb.Append(']');
        }

        private static double TruncateToTenth(double seconds) {
            // the 1st rounding absorbs float error, eg 2.9999999999 as 3
            return Math.Floor(Math.Round(seconds, 7) * 10.0) / 10.0;
        }

        // any value held by a field or a node of the declaration
        private static void AppendValue(StringBuilder sb, object value) {
            switch (value) {
                case string text:
                    AppendString(sb, text);
                    break;
                case long integer:
                    sb.Append(integer.ToString(CultureInfo.InvariantCulture));
                    break;
                case float single:
                    AppendNumber(sb, single);
                    break;
                case double number:
                    AppendNumber(sb, number);
                    break;
                case ReportNode node:
                    sb.Append('{');
                    for (int i = 0; i < node.Entries.Count; i++) {
                        AppendKey(sb, node.Entries[i].Key, i);
                        AppendValue(sb, node.Entries[i].Value);
                    }
                    sb.Append('}');
                    break;
                case IEnumerable<object> items:
                    sb.Append('[');
                    int index = 0;
                    foreach (var item in items) {
                        if (index++ > 0) {
                            sb.Append(", ");
                        }
                        AppendValue(sb, item);
                    }
                    sb.Append(']');
                    break;
                default:
                    throw new ArgumentException(
                        "cannot write as JSON: " + (value ?? "null"));
            }
        }

        // float and double are formatted by their own type: widening a float
        // first can round its last printed digit the other way
        private static void AppendNumber(StringBuilder sb, float value) {
            CheckFinite(value);
            sb.Append(value.ToString("F1", CultureInfo.InvariantCulture));
        }

        private static void AppendNumber(StringBuilder sb, double value) {
            CheckFinite(value);
            sb.Append(value.ToString("F1", CultureInfo.InvariantCulture));
        }

        private static void CheckFinite(double value) {
            if (double.IsNaN(value) || double.IsInfinity(value)) {
                throw new ArgumentException("JSON has no number: " + value);
            }
        }

        // the i-th key of an object, w/ the comma before it
        private static void AppendKey(StringBuilder sb, string key, int i) {
            if (i > 0) {
                sb.Append(", ");
            }
            AppendString(sb, key);
            sb.Append(": ");
        }

        private static void AppendString(StringBuilder sb, string text) {
            if (text == null) {
                throw new ArgumentException("a text of the report is null");
            }

            sb.Append('"');
            foreach (var c in text) {
                if (c == '"' || c == '\\') {
                    sb.Append('\\').Append(c);
                } else if (c == '\n') {
                    sb.Append("\\n");
                } else if (c == '\r') {
                    sb.Append("\\r");
                } else if (c == '\t') {
                    sb.Append("\\t");
                } else if (c < ' ') {
                    sb.Append("\\u").Append(
                        ((int)c).ToString("x4", CultureInfo.InvariantCulture));
                } else {
                    sb.Append(c);
                }
            }
            sb.Append('"');
        }
    }
}
