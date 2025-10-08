# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['autoclicker.py'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=['tkinter', 'matplotlib', 'numpy', 'scipy', 'pandas', 'PIL.ImageTk', 'PIL.ImageDraw', 'PIL.ImageFont', 'cv2.dnn', 'cv2.ml', 'cv2.objdetect', 'cv2.face', 'cv2.photo', 'cv2.video', 'cv2.videoio', 'PyQt5.QtNetwork', 'PyQt5.QtSql', 'PyQt5.QtWebKit', 'PyQt5.QtXml', 'PyQt5.QtTest', 'PyQt5.QtMultimedia'],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='AutoClicker_Pro',
    debug=False,
    bootloader_ignore_signals=False,
    strip=True,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['icon.ico'],
)
