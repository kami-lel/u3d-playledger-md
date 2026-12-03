// browser download of a session file, called from PlayledgerFile.cs
mergeInto(LibraryManager.library, {
    PlayledgerDownloadText: function (filenamePtr, contentPtr) {
        var filename = UTF8ToString(filenamePtr);
        var content = UTF8ToString(contentPtr);
        var blob = new Blob([content], {type: "application/json;charset=utf-8"});
        var url = URL.createObjectURL(blob);
        var anchor = document.createElement("a");
        anchor.href = url;
        anchor.download = filename;
        anchor.style.display = "none";
        document.body.appendChild(anchor);
        anchor.click();
        document.body.removeChild(anchor);
        // give the browser time to start the download before the url dies
        setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
    }
});
