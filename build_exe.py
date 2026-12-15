import PyInstaller.__main__

PyInstaller.__main__.run([
    "main.py",
    "--name=CopyNotify",
    "--onefile",
    "--windowed",
    "--icon=assets/icon.ico",
    "--hidden-import=pystray",
    "--add-data=settings.py;.",
    "--add-data=clipboard_monitor.py;.",
    "--add-data=toast_window.py;.",
    "--add-data=history.py;.",
    "--add-data=locales.py;.",
    "--add-data=tray.py;.",
    "--add-data=assets/icon.ico;assets/",
    "--clean",
])
