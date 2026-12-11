from pathlib import Path
import tempfile
import sys
import json
from PySide6.QtGui import QImage
from PySide6.QtWidgets import QApplication
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'desktop'))
from engine import Journal, LEVELS, FACES
app = QApplication([])
with tempfile.TemporaryDirectory() as d:
    path = Path(d) / 'test.db'
    j = Journal(path)
    for i in range(6):
        j.react('snack', 'casual')
    j.react('sleep', 'school', False)
    assert Journal(path).state() == (6, 'sleepy')
    assert len(j.search('milestone')) == 2 and not j.search('sleep')
    assert len(j.search('snack')) == 6
for mode, count in [('school',19),('casual',47)]:
    folder = root / 'assets' / mode
    images = list(folder.glob('*.webp'))
    assert len(images) == count
    for image in images:
        pix = QImage(str(image))
        assert not pix.isNull() and pix.hasAlphaChannel(), image
    for name in FACES[mode].values():
        assert (folder / (name+'.webp')).exists(), name
json.loads((root / 'desktop/config.jsonc').read_text())
print('Journal and artwork checks passed')
