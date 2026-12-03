using System;
using System.Globalization;
using System.IO;
using System.Runtime.InteropServices;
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
    /// // in a web build, hand it to the browser instead
    /// bool isDownloaded = PlayledgerFile.Download(
    ///     PlayledgerFile.GetFileName(startClock), spec, session);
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

        /// <summary>
        /// hands the whole session to the browser as a download. Only a WebGL
        /// player can: elsewhere <see cref="Save"/> the file instead
        /// </summary>
        /// <param name="name">file name the browser saves, see
        /// <see cref="GetFileName"/></param>
        /// <returns>if the browser took the download, ie a WebGL player; a
        /// failure logs a warning</returns>
        public static bool Download(
            string name,
            ReportSpec spec,
            Session session
        ) {
#if UNITY_WEBGL && !UNITY_EDITOR
            try {
                PlayledgerDownloadText(
                    name,
                    PlayledgerJson.Build(spec, session)
                );
            } catch (Exception e) {
                Debug.LogWarning(
                    "Playledger:\tfail to download session: " + e);
                return false;
            }
            if (Debug.isDebugBuild) {
                Debug.Log("Playledger:\tdownload started " + name);
            }
            return true;
#else
            return false;
#endif
        }

        // constants  ##########################################################
        private const string FILE_PREFIX = "u3d-playledger-md-session-";
        private const string TIME_FORMAT = "yyyy-MM-dd_HH_mm_ss";
        private const string MOCK_SUFFIX = "-mock";
        private const string FILE_EXTENSION = ".json";

#if UNITY_WEBGL && !UNITY_EDITOR
        // private methods  ####################################################
        // Plugins/WebGL/PlayledgerDownload.jslib
        [DllImport("__Internal")]
        private static extern void PlayledgerDownloadText(
            string filename,
            string content
        );
#endif
    }
}
