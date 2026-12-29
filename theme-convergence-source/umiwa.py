"""Draws Umiwa for the Convergence theme: images/umiwa-logo.svg (round logo) and images/umiwa.svg (home banner).

    python3 umiwa.py

umiwa_art.py is the drawing script of the Umiwa theme. It draws that theme's pictures into a temporary folder; only
the logo and the singer are kept here.
"""
import re
import runpy
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMAGES = HERE.parent / 'theme-convergence' / 'images'

with tempfile.TemporaryDirectory() as folder:
    sys.argv = ['umiwa_art.py', folder]
    art = runpy.run_path(str(HERE / 'umiwa_art.py'))
    shutil.copy(Path(folder) / 'umiwa-logo.svg', IMAGES / 'umiwa-logo.svg')

body = re.sub(r'<\w+ [^>]*>', art['once'], art['sing'])
(IMAGES / 'umiwa.svg').write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="44 14 332 286" width="332" height="286">{body}</svg>\n')
