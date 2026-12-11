"""Opt-in probes. Never save window titles, command lines or media metadata."""
import os
import shutil
import subprocess
from pathlib import Path
import psutil


def probe(*command):
    if not shutil.which(command[0]):
        return ''
    try:
        result = subprocess.run(command, capture_output=True, timeout=1, text=True)
        return result.stdout.strip() if result.returncode == 0 else ''
    except (OSError, subprocess.SubprocessError, UnicodeError):
        return ''


class Monitor:
    def __init__(self):
        self.previous = {}
        self.log = Path('/var/log/pacman.log')
        psutil.cpu_percent()

    def changed(self, key, value):
        old = self.previous.get(key,value)
        self.previous[key] = value
        return old != value

    def poll(self, get):
        lines = []
        if get('monitor',False):
            battery = psutil.sensors_battery()
            alerts = {
                'battery': (battery and not battery.power_plugged and battery.percent < 16,'Battery low. Save your work and plug in.'),
                'storage': (psutil.disk_usage('/').percent>90,'Less than 10% disk space left. Check your storage.'),
                'cpu': (psutil.cpu_percent()>90,'CPU usage is over 90%. Check System Monitor.'),
                'memory': (psutil.virtual_memory().percent>90,'RAM is nearly full. Check System Monitor.')
            }
            for key,(active,message) in alerts.items():
                if active and not self.previous.get(key):
                    lines.append(message)
                self.previous[key] = bool(active)
        if get('network',False):
            status = probe('nmcli','-t','-f','STATE','general')
            wifi = probe('nmcli','radio','wifi')
            if status and self.changed('network',status):
                lines.append('Network status: '+status)
            if wifi and self.changed('wifi',wifi):
                lines.append('Wi-Fi radio: '+wifi)
        if get('music',False):
            playing = probe('playerctl','status')=='Playing'
            if self.changed('music',playing) and playing:
                track = probe('playerctl','metadata','xesam:title')[:90]
                lines.append('Soundtrack time. '+track)
        if get('apps',False):
            allowed = {'firefox','kate','konsole','dolphin','steam','vlc'}
            running = set()
            for proc in psutil.process_iter(['name','uids']):
                try:
                    if proc.info['uids'] and proc.info['uids'].real==os.getuid() and proc.info['name'] in allowed:
                        running.add(proc.info['name'])
                except (psutil.Error,KeyError):
                    continue
            opened = running-self.previous.get('apps',running)
            self.previous['apps'] = running
            if opened:
                lines.append('Opening '+sorted(opened)[0]+'? Give that project a good title.')
        if get('transactions',False):
            try:
                end = self.log.stat().st_size
                start = self.previous.get('offset',end)
                self.previous['offset'] = end
                if end > start:
                    with self.log.open('rb') as log:
                        log.seek(max(start,end-16384))
                        data = log.read()
                    if b'error:' in data:
                        lines.append('Pacman logged an error. Check the transaction history.')
                    elif b'[ALPM] transaction completed' in data:
                        lines.append('Package transaction complete. Nice.')
            except OSError:
                pass
        return lines
