using System.Collections.Generic;

namespace Playledger {
    /// <summary>
    /// what the report sums up across the runs of a session, before the runs
    /// themselves. Reached through <see cref="ReportSpec.Summary"/>
    /// </summary>
    /// <example>
    /// <code>
    /// spec.Summary.Only("status", "Lost")
    ///     .SplitBy("mode")
    ///     .CountPie("Death Causes", "deathCause")
    ///     .RunBars("Final Score vs Run", "score", "Score");
    /// </code>
    /// </example>
    public class SummarySpec {
        // Public Methods  #####################################################
        /// <summary>
        /// replaces the summary heading, <c>Session Summary</c> by default
        /// </summary>
        public SummarySpec Titled(string title) {
            this.title = title;
            return this;
        }

        /// <summary>
        /// counts only the runs whose field holds the value
        /// </summary>
        public SummarySpec Only(string field, string value) {
            return Only(When.Equals(field, value));
        }

        /// <summary>
        /// counts only the runs meeting the condition, a later call replaces
        /// the earlier one
        /// </summary>
        public SummarySpec Only(Condition condition) {
            only = condition;
            return this;
        }

        /// <summary>
        /// repeats every block once per value of the field, when the counted
        /// runs hold 2 or more
        /// </summary>
        /// <param name="order">values listed first, in this order</param>
        public SummarySpec SplitBy(string field, params string[] order) {
            split = new ReportNode().Add("field", field);
            AddOrder(split, order);
            return this;
        }

        /// <summary>
        /// adds a pie counting the runs by the value of the field
        /// </summary>
        /// <param name="order">values listed first, in this order</param>
        public SummarySpec CountPie(
            string title,
            string field,
            params string[] order
        ) {
            ReportNode block = new ReportNode()
                .Add("type", "countPie")
                .Add("title", title)
                .Add("field", field);
            AddOrder(block, order);
            blocks.Add(block);
            return this;
        }

        /// <summary>
        /// adds a bar chart of the field, one bar per run. Every counted run
        /// must have the field
        /// </summary>
        public SummarySpec RunBars(string title, string field, string yLabel) {
            blocks.Add(new ReportNode()
                .Add("type", "runBars")
                .Add("title", title)
                .Add("yLabel", yLabel)
                .Add("field", field));
            return this;
        }

        // internal members  ###################################################
        // writes the summary keys of the report object
        internal void WriteTo(ReportNode report) {
            if (title != null) {
                report.Add("summaryTitle", title);
            }
            if (only != null) {
                report.Add("summaryOnly", only.ToNode());
            }
            if (split != null) {
                report.Add("summarySplit", split);
            }
            report.Add("summary", blocks);
        }

        // private members  ####################################################
        private readonly List<ReportNode> blocks = new List<ReportNode>();
        private string title;
        private Condition only;
        private ReportNode split;

        // private methods  ####################################################
        private static void AddOrder(ReportNode node, string[] order) {
            if (order != null && order.Length > 0) {
                node.Add("order", (string[])order.Clone());
            }
        }

        // constructor  ########################################################
        internal SummarySpec() { }
    }
}
