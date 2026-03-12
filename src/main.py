"""
Solvila - Entry Point

This is the main entry point for PyInstaller builds.
"""

import sys
import os

# Add the src directory to path for imports
if getattr(sys, 'frozen', False):
    # Running as compiled
    bundle_dir = sys._MEIPASS
else:
    # Running as script
    bundle_dir = os.path.dirname(os.path.abspath(__file__))

sys.path.insert(0, bundle_dir)

from solvila.cli import main

if __name__ == "__main__":
    main()
