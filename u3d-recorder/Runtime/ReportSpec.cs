using System.Collections.Generic;

namespace Playledger {
    /// <summary>
    /// declares what a report shows: its title and blocks. Declare it once,
    /// then save it along each session
    /// </summary>
    /// <example>
    /// <code>
    /// ReportSpec spec = new ReportSpec("My Game Analytics");
    /// spec.Summary.CountPie("Death Causes", "deathCause");
    /// spec.Run.Fact("Mode", "mode")
    ///     .Fact("Death Height", "deathHeight", Format.Signed1,
    ///         When.Equals("status", "Lost"));
    /// </code>
    /// </example>
    public class ReportSpec {
        // Public Members  #####################################################
        /// <summary>
        /// first part of the report's main heading
        /// </summary>
        public string Title {
            get;
        }

        /// <summary>
        /// what the report sums up across runs
        /// </summary>
        public SummarySpec Summary {
            get;
        } = new SummarySpec();

        /// <summary>
        /// what the report shows for every run
        /// </summary>
        public RunSpec Run {
            get;
        } = new RunSpec();

        // constructor  ########################################################
        public ReportSpec(string title) {
            Title = title ?? string.Empty;
        }
    }

    /// <summary>
    /// how a number prints
    /// </summary>
    public enum Format {
        /// <summary>as is, up to 1 decimal</summary>
        Text,
        /// <summary>exactly 1 decimal</summary>
        Fixed1,
        /// <summary>exactly 1 decimal, always signed</summary>
        Signed1
    }

    /// <summary>
    /// test of a run's field against a text, made by <see cref="When"/>
    /// </summary>
    public class Condition {
        internal Condition(string field, string value, bool isNegated) {
            this.field = field;
            this.value = value;
            this.isNegated = isNegated;
        }

        internal ReportNode ToNode() {
            return new ReportNode()
                .Add("field", field)
                .Add(isNegated ? "notEquals" : "equals", value);
        }

        private readonly string field;
        private readonly string value;
        private readonly bool isNegated;
    }

    /// <summary>
    /// makes each kind of <see cref="Condition"/>
    /// </summary>
    public static class When {
        /// <returns>condition met if the run's field holds the value
        /// </returns>
        public static Condition Equals(string field, string value) {
            return new Condition(field, value, false);
        }

        /// <returns>condition met if the run lacks the field or it holds
        /// another value</returns>
        public static Condition NotEquals(string field, string value) {
            return new Condition(field, value, true);
        }
    }

    // one JSON object of the declaration, keys kept in the order added
    internal sealed class ReportNode {
        public IReadOnlyList<KeyValuePair<string, object>> Entries => entries;

        public ReportNode Add(string key, object value) {
            entries.Add(new KeyValuePair<string, object>(key, value));
            return this;
        }

        // the default format is left unwritten
        public void AddFormat(Format format) {
            if (format == Format.Fixed1) {
                Add("format", "fixed1");
            } else if (format == Format.Signed1) {
                Add("format", "signed1");
            }
        }

        private readonly List<KeyValuePair<string, object>> entries =
            new List<KeyValuePair<string, object>>();
    }
}
