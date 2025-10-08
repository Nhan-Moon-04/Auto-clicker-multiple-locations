import sys
from cx_Freeze import setup, Executable

# Dependencies are automatically detected, but it might need
# fine tuning.
build_options = {
    'packages': [],
    'excludes': [],
    'include_files': []
}

base = 'Win32GUI' if sys.platform == 'win32' else None

executables = [
    Executable('autoclicker.py', base=base, target_name='AutoClicker.exe')
]

setup(
    name='AutoClicker',
    version='1.0',
    description='AutoClicker for educational purposes',
    options={'build_exe': build_options},
    executables=executables
)