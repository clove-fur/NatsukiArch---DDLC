import hashlib
from pathlib import Path
import json
from PySide6.QtGui import QImage
root = Path(__file__).resolve().parents[1]/'assets'
items = {}
for path in sorted(root.glob('**/*')):
    if path.suffix not in ['.png','.webp']:
        continue
    img = QImage(str(path))
    assert not img.isNull()
    items[str(path.relative_to(root))] = dict(width=img.width(), height=img.height(),
        alpha=img.hasAlphaChannel(), sha256=hashlib.sha256(path.read_bytes()).hexdigest())
(root/'index.json').write_text(json.dumps(items,indent=2)+'\n')
