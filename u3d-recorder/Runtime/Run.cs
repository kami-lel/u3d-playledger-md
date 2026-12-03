using System;
using System.Collections.Generic;

namespace Playledger {
    /// <summary>
    /// data of one run: named fields, sampled series, and timed events. Made
    /// by <see cref="Session.AddRun"/>
    /// </summary>
    public class Run {
        // Public Methods  #####################################################
        /// <summary>
        /// sets a text field, replacing an earlier value of that name
        /// </summary>
        public void Set(string field, string value) {
            fields.Set(field, value ?? string.Empty);
        }

        /// <summary>
        /// sets an integer field
        /// </summary>
        public void Set(string field, long value) {
            fields.Set(field, value);
        }

        /// <summary>
        /// sets a decimal field, written w/ 1 decimal
        /// </summary>
        public void Set(string field, float value) {
            fields.Set(field, value);
        }

        /// <summary>
        /// sets a decimal field, written w/ 1 decimal
        /// </summary>
        public void Set(string field, double value) {
            fields.Set(field, value);
        }

        /// <summary>
        /// adds one row to a series. Rows are charted in the order added, so
        /// sample at a regular interval
        /// </summary>
        /// <param name="series">name given to
        /// <see cref="Session.DefineSeries"/></param>
        /// <param name="elapsedS">seconds since the run started</param>
        /// <param name="values">one per defined column, in that order</param>
        public void Sample(
            string series,
            double elapsedS,
            params float[] values
        ) {
            int columnCount = session.GetColumns(series).Length;
            if (values == null || values.Length != columnCount) {
                throw new ArgumentException(
                    "series " + series + " takes " + columnCount + " values");
            }

            AddRow(samples, series, new Row(elapsedS, values));
        }

        /// <summary>
        /// records that an event happened
        /// </summary>
        /// <param name="name">kind of event, as the report names it</param>
        /// <param name="elapsedS">seconds since the run started</param>
        /// <param name="values">values of the event, matched by position to
        /// the columns of its report table</param>
        public void Event(
            string name,
            double elapsedS,
            params float[] values
        ) {
            AddRow(
                events,
                name,
                new Row(elapsedS, values ?? Array.Empty<float>())
            );
        }

        // internal members  ###################################################
        // one timed row of a series or an event
        internal readonly struct Row {
            public readonly double ElapsedS;
            public readonly float[] Values;

            public Row(double elapsedS, float[] values) {
                ElapsedS = elapsedS;
                // the caller may reuse its array
                Values = (float[])values.Clone();
            }
        }

        internal OrderedMap<object> Fields => fields;
        internal OrderedMap<List<Row>> Samples => samples;
        internal OrderedMap<List<Row>> Events => events;

        internal string[] GetColumns(string series) {
            return session.GetColumns(series);
        }

        // private members  ####################################################
        private readonly Session session;
        private readonly OrderedMap<object> fields = new OrderedMap<object>();
        private readonly OrderedMap<List<Row>> samples =
            new OrderedMap<List<Row>>();
        private readonly OrderedMap<List<Row>> events =
            new OrderedMap<List<Row>>();

        // private methods  ####################################################
        private static void AddRow(
            OrderedMap<List<Row>> map,
            string name,
            Row row
        ) {
            if (!map.TryGet(name, out List<Row> rows)) {
                rows = new List<Row>();
                map.Set(name, rows);
            }

            rows.Add(row);
        }

        // constructor  ########################################################
        internal Run(Session session) {
            this.session = session;
        }
    }

    // map of names which keeps the order they were first set, so the same data
    // always writes the same file
    internal sealed class OrderedMap<T> {
        public IReadOnlyList<string> Keys => keys;

        public T this[string key] => values[key];

        public void Set(string key, T value) {
            if (string.IsNullOrEmpty(key)) {
                throw new ArgumentException("a name is required");
            }
            if (!values.ContainsKey(key)) {
                keys.Add(key);
            }

            values[key] = value;
        }

        public bool TryGet(string key, out T value) {
            if (string.IsNullOrEmpty(key)) {
                throw new ArgumentException("a name is required");
            }

            return values.TryGetValue(key, out value);
        }

        private readonly List<string> keys = new List<string>();
        private readonly Dictionary<string, T> values =
            new Dictionary<string, T>();
    }
}
