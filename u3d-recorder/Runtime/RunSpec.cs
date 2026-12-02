using System;
using System.Collections.Generic;

namespace Playledger {
    /// <summary>
    /// what the report shows for every run: blocks, printed in the order
    /// declared. Reached through <see cref="ReportSpec.Run"/>
    /// </summary>
    /// <example>
    /// <code>
    /// spec.Run.Fact("Mode", "mode")
    ///     .Heading("Final Score", "score")
    ///     .EventTable("banana", "Banana Count", columns: "y");
    /// </code>
    /// </example>
    public class RunSpec {
        // Public Methods  #####################################################
        /// <summary>
        /// adds a heading, optionally followed by <c>: value suffix</c> of a
        /// field. Skipped for a run lacking that field
        /// </summary>
        /// <param name="level">number of <c>#</c> of the heading</param>
        public RunSpec Heading(
            string text,
            string field = null,
            Format format = Format.Text,
            string suffix = null,
            int level = 4
        ) {
            ReportNode block = AddBlock("heading")
                .Add("level", (long)level)
                .Add("text", text);
            if (field != null) {
                block.Add("field", field);
                block.AddFormat(format);
                if (suffix != null) {
                    block.Add("suffix", suffix);
                }
            }

            return this;
        }

        /// <summary>
        /// adds a line <c>- label: value</c>. Facts declared one after another
        /// form one list
        /// </summary>
        /// <param name="when">shows the line only for runs meeting it</param>
        public RunSpec Fact(
            string label,
            string field,
            Format format = Format.Text,
            Condition when = null
        ) {
            ReportNode item = new ReportNode()
                .Add("label", label)
                .Add("field", field);
            item.AddFormat(format);
            if (when != null) {
                item.Add("when", when.ToNode());
            }

            if (openFacts == null) {
                List<ReportNode> items = new List<ReportNode>();
                AddBlock("facts").Add("items", items);
                openFacts = items;
            }
            openFacts.Add(item);

            return this;
        }

        /// <summary>
        /// adds a line chart of one series column against another, skipped for
        /// a run w/ under 2 samples
        /// </summary>
        /// <param name="series">name given to
        /// <see cref="Session.DefineSeries"/></param>
        /// <param name="yLabel">y axis label, <paramref name="y"/> if null
        /// </param>
        /// <param name="min">bottom of the y axis, give both bounds or neither
        /// </param>
        /// <param name="max">top of the y axis</param>
        public RunSpec LineChart(
            string title,
            string series,
            string y,
            string x = "t",
            string xLabel = "Elapsed (s)",
            string yLabel = null,
            AxisBound? min = null,
            AxisBound? max = null
        ) {
            if (min.HasValue != max.HasValue) {
                throw new ArgumentException(
                    "line chart takes both min and max, or neither: " + title);
            }

            ReportNode block = AddBlock("line")
                .Add("title", title)
                .Add("series", series)
                .Add("x", x)
                .Add("y", y)
                .Add("xLabel", xLabel)
                .Add("yLabel", yLabel ?? y);
            if (min.HasValue) {
                block.Add("min", min.Value.Value)
                    .Add("max", max.Value.Value);
            }

            return this;
        }

        /// <summary>
        /// adds a pie whose slices are fields of the run. A slice absent or
        /// not above 0 is left out
        /// </summary>
        public RunSpec PieOfFields(
            string title,
            params (string label, string field)[] slices
        ) {
            List<ReportNode> nodes = new List<ReportNode>();
            foreach (var slice in slices) {
                nodes.Add(new ReportNode()
                    .Add("label", slice.label)
                    .Add("field", slice.field));
            }
            AddBlock("pie").Add("title", title).Add("slices", nodes);

            return this;
        }

        /// <summary>
        /// adds a counting heading and a table of when an event happened
        /// </summary>
        /// <param name="eventName">name given to <see cref="Run.Event"/>
        /// </param>
        public RunSpec EventTable(string eventName, string title) {
            return EventTable(eventName, title, Array.Empty<string>());
        }

        /// <inheritdoc cref="EventTable(string, string)"/>
        /// <param name="columns">name of the event's first value</param>
        public RunSpec EventTable(
            string eventName,
            string title,
            string columns
        ) {
            return EventTable(eventName, title, new[] { columns });
        }

        /// <inheritdoc cref="EventTable(string, string)"/>
        /// <param name="columns">names of the event's values, by position
        /// </param>
        public RunSpec EventTable(
            string eventName,
            string title,
            string[] columns
        ) {
            ReportNode block = AddBlock("events")
                .Add("event", eventName)
                .Add("title", title);
            if (columns != null && columns.Length > 0) {
                block.Add("columns", (string[])columns.Clone());
            }

            return this;
        }

        // internal members  ###################################################
        internal IReadOnlyList<ReportNode> Blocks => blocks;

        // private members  ####################################################
        private readonly List<ReportNode> blocks = new List<ReportNode>();
        // items of the facts block still taking lines, null once another block
        // follows it
        private List<ReportNode> openFacts;

        // private methods  ####################################################
        private ReportNode AddBlock(string type) {
            openFacts = null;
            ReportNode block = new ReportNode().Add("type", type);
            blocks.Add(block);

            return block;
        }

        // constructor  ########################################################
        internal RunSpec() { }
    }

    /// <summary>
    /// one end of a chart axis: a number, or the name of a run field holding
    /// one
    /// </summary>
    public readonly struct AxisBound {
        public static implicit operator AxisBound(long number) {
            return new AxisBound(number);
        }

        public static implicit operator AxisBound(float number) {
            return new AxisBound(number);
        }

        public static implicit operator AxisBound(double number) {
            return new AxisBound(number);
        }

        public static implicit operator AxisBound(string field) {
            return new AxisBound(field);
        }

        internal readonly object Value;

        private AxisBound(object value) {
            Value = value;
        }
    }
}
