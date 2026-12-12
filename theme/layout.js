(function () {
    var screens = desktops();
    if (!screens.length || !panels().length) return "WAIT";
    for (var i = 0; i < screens.length; ++i) {
        var d = screens[i];
        d.wallpaperPlugin = "org.kde.image";
        d.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
        d.writeConfig("Image", "file:///usr/share/wallpapers/Afterglow.png");
        d.writeConfig("PreviewImage", "file:///usr/share/wallpapers/Afterglow.png");
    }
    var dock = panels()[0];
    dock.location = "bottom";
    dock.height = 52;
    dock.alignment = "center";
    dock.floating = true;
    var width = Math.min(938, Math.round(screenGeometry(dock.screen).width * 0.88));
    if (width > 640) {
        dock.minimumLength = width;
        dock.maximumLength = width;
    }
    var items = dock.widgets();
    for (var j = 0; j < items.length; ++j) {
        var w = items[j];
        w.currentConfigGroup = ["General"];
        if (w.type === "org.kde.plasma.kickoff") w.writeConfig("icon", "natsuki-welcome");
        if (w.type === "org.kde.plasma.icontasks") {
            w.writeConfig("launchers", ["applications:natsuki-control.desktop","applications:natsuki-settings.desktop","applications:natsuki-ai.desktop","applications:org.kde.dolphin.desktop","applications:firefox.desktop","applications:org.kde.konsole.desktop","applications:natsuki-store.desktop"]);
        }
        if (w.type === "org.kde.plasma.digitalclock") {
            w.writeConfig("showDate", false);
            w.writeConfig("dateFormat", "shortDate");
        }
    }
    return "PETAL_OK";
})()
