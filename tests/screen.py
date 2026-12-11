"""Save a framebuffer from the diskless test VM, never a user's desktop."""
import socket
import json
from pathlib import Path
with socket.socket(socket.AF_UNIX) as s:
    s.settimeout(8)
    s.connect('monitor.sock')
    stream=s.makefile('rb')
    json.loads(stream.readline())
    for cmd in [{'execute':'qmp_capabilities'},{'execute':'screendump','arguments':{'filename':str(Path('live.ppm').absolute())}}]:
        s.sendall((json.dumps(cmd)+'\r\n').encode())
        while True:
            result=json.loads(stream.readline())
            if 'error' in result:
                raise RuntimeError(result)
            if 'return' in result:
                break
