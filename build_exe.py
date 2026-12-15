import PyInstaller.__main__

PyInstaller.__main__.run([
    "main.py",
    "--name=CopyNotify",
    "--onefile",
    "--windowed",
    "--icon=assets/icon.ico",
    "--hidden-import=pystray",
    "--hidden-import=win32gui",
    "--hidden-import=win32api",
    "--hidden-import=win32con",
    "--add-data=settings.py;.",
    "--add-data=windows_api.py;.",
    "--add-data=content.py;.",
    "--add-data=toast.py;.",
    "--add-data=tray.py;.",
    "--add-data=monitor.py;.",
    "--add-data=assets/icon.ico;assets/",
    "--clean",
])
