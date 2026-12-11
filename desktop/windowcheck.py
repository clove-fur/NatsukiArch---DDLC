"""Test VM only. Use the same user's graphical session environment."""
import os
import subprocess
env = os.environ.copy()
env['XDG_RUNTIME_DIR'] = '/run/user/'+str(os.getuid())
env['DBUS_SESSION_BUS_ADDRESS'] = 'unix:path='+env['XDG_RUNTIME_DIR']+'/bus'
settings = subprocess.check_output(['systemctl','--user','show-environment'],env=env,text=True)
for line in settings.splitlines():
    name,_,value=line.partition('=')
    if name in ('DISPLAY','XAUTHORITY'):
        env[name]=value
import sys
if len(sys.argv)>1:
    subprocess.run(["xdotool","search","--onlyvisible","--name",".","getwindowname","%@"],env=env)
    sys.exit(0)
result = subprocess.run(['xdotool','search','--onlyvisible','--name','NatsukiArch Linux Installer'],env=env)
raise SystemExit(result.returncode)
