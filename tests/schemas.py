"""Validate our overrides against the specific installer version being compiled."""
from pathlib import Path
import sys
import jsonschema
import yaml

source = Path(sys.argv[1]) / 'src/modules'
folder = Path(__file__).resolve().parents[1] / 'installer/etc/calamares/modules'
for config in folder.glob('*.conf'):
    schema = source / config.stem / (config.stem + '.schema.yaml')
    jsonschema.validate(yaml.safe_load(config.read_text()),yaml.safe_load(schema.read_text()))
    print('Validated', config.name)
