using System;
using System.Globalization;
using System.IO;
using System.Text;
using UnityEngine;

namespace Playledger {
    /// <summary>
    /// gets a session out of the game as a <c>.json</c> file
    /// </summary>
    /// <example>
    /// <code>
    /// string path = Path.Combine(
    ///     Application.persistentDataPath,
    ///     PlayledgerFile.GetFileName(startClock));
    /// bool isSaved = PlayledgerFile.Save(path, spec, session);
    /// </code>
    /// </example>
    public static class PlayledgerFile {
        // Public Methods  #####################################################
        /// <returns>name of the session file, sorting by start time</returns>
        /// <param name="start">when the session started, local time</param>
        /// <param name="isMock">whether the session holds made up data</param>
        public static string GetFileName(DateTime start, bool isMock = false) {
            return FILE_PREFIX
                + start.ToString(TIME_FORMAT, CultureInfo.InvariantCulture)
                + (isMock ? MOCK_SUFFIX : string.Empty)
                + FILE_EXTENSION;
        }

        /// <summary>
        /// writes the whole session to <paramref name="path"/>, replacing the
        /// file and making its folder when missing
        /// </summary>
        /// <returns>if the file was written, a failure logs a warning
        /// </returns>
        public static bool Save(
            string path,
            ReportSpec spec,
            Session session
        ) {
            try {
                string json = PlayledgerJson.Build(spec, session);
                string folder = Path.GetDirectoryName(path);
                if (!string.IsNullOrEmpty(folder)) {
                    Directory.CreateDirectory(folder);
                }
                File.WriteAllText(path, json, new UTF8Encoding(false));
            } catch (Exception e) {
                Debug.LogWarning("Playledger:\tfail to save session: " + e);
                return false;
            }

            return true;
        }

        // constants  ##########################################################
        private const string FILE_PREFIX = "u3d-playledger-md-session-";
        private const string TIME_FORMAT = "yyyy-MM-dd_HH_mm_ss";
        private const string MOCK_SUFFIX = "-mock";
        private const string FILE_EXTENSION = ".json";
    }
}
