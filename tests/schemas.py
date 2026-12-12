"""Validate our overrides against the specific installer version being compiled."""
from pathlib import Path
import sys
import jsonschema
import yaml

source = Path(sys.argv[1]) / 'src/modules'
folder = Path(__file__).resolve().parents[1] / 'installer/etc/calamares/modules'
for config in folder.glob('*.conf'):
    schema = source / config.stem / (config.stem + '.schema.yaml')
    values=yaml.safe_load(config.read_text())
    # Calamares 3.4.2 ships an array wrapper in the unpackfsc schema.
    # Its C++ setConfigurationMap and example config read a single item.
    rules=yaml.safe_load(schema.read_text())
    if config.stem=='unpackfsc':
        rules=rules['properties']['unpack']['items']
        assert values==dict(source='/opt/natsuki-image/root.sfs',sourcefs='squashfs',destination='/')
    jsonschema.validate(values,rules)
    print('Validated', config.name)
