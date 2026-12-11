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
import os
with tempfile.TemporaryDirectory() as d:
    os.environ['XDG_DATA_HOME'] = d
    import app as desktop
    for mode in ['control','welcome','marketplace','store','diagnostics','settings']:
        window = desktop.Window(mode)
        window.show()
        app.processEvents()
        window.close()
    w = desktop.Companion()
    w.react('snack')
    desktop.prefs.setValue('pack','school')
    w.refresh()
    assert not w.pixmap().isNull()
    assert desktop.journal.state()==(1,'happy')
    w.react('sleep')
    assert desktop.journal.state()[1]=='sleepy'
    w.react('wake')
    w.close()
    print('All Qt windows and companion smoke tests passed')
import hashlib
index = json.loads((root/'assets/index.json').read_text())
assert len(index)==68
for rel,meta in index.items():
    path = root/'assets'/rel
    assert hashlib.sha256(path.read_bytes()).hexdigest()==meta['sha256'], rel
    image = QImage(str(path))
    assert (image.width(),image.height())==(meta['width'],meta['height'])
print('All 68 artwork checksums match')
from monitor import Monitor
m = Monitor()
assert m.poll(lambda key,default:False)==[]
assert not m.changed('network','offline')
assert m.changed('network','online')
assert not m.changed('network','online')
print('Monitoring defaults and network transitions passed')
