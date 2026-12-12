"""Drive the stock Calamares UI exclusively through a disposable QEMU guest."""
import csv,io,json,os,secrets,socket,string,subprocess,sys,time
from pathlib import Path
from PIL import Image,ImageOps
if os.getenv('RUNNER_ENVIRONMENT')!='github-hosted':
    raise SystemExit('Only for the hosted test runner')
time.sleep(2)
s=socket.socket(socket.AF_UNIX)
s.settimeout(30)
s.connect('monitor.sock')
stream=s.makefile('rb')
json.loads(stream.readline())
def qmp(command,**args):
    s.sendall((json.dumps(dict(execute=command,arguments=args))+'\r\n').encode())
    while True:
        response=json.loads(stream.readline())
        if 'error' in response:
            raise RuntimeError(response)
        if 'return' in response:
            return response['return']
qmp('qmp_capabilities')
devices=qmp('query-block')
disks=[d['inserted'] for d in devices if d.get('inserted',{}).get('drv')=='qcow2']
assert len(disks)==1 and Path(disks[0]['file']).resolve()==Path('test.qcow2').resolve()
def key(k,delay=.2):
    qmp('human-monitor-command',**{'command-line':'sendkey '+k+' 60'})
    time.sleep(delay)
def write(txt):
    for c in txt:key(('shift-' if c.isupper() else '')+c.lower(),.1)
def capture(name):
    qmp('screendump',filename=str(Path('frame.ppm').absolute()))
    img=Image.open('frame.ppm').convert('RGB')
    img.save('captures/'+name+'.png')
    return img
def ocr(im):
    stream=io.BytesIO()
    ImageOps.grayscale(im).resize((im.width*2,im.height*2)).save(stream,'PNG')
    out=subprocess.check_output(['tesseract','stdin','stdout','--psm','11','tsv'],input=stream.getvalue(),stderr=subprocess.DEVNULL)
    return list(csv.DictReader(io.StringIO(out.decode()),delimiter='\t',quoting=csv.QUOTE_NONE))
def words(items):
    return ' '.join((item.get('text') or '').lower() for item in items).strip()
def click(im,x,y):
    events=[dict(type='abs',data=dict(axis=a,value=int(v*32767/size))) for a,v,size in [('x',x,im.width),('y',y,im.height)]]
    qmp('input-send-event',events=events)
    time.sleep(.2)
    for down in (True,False):
        qmp('input-send-event',events=[dict(type='btn',data=dict(button='left',down=down))])
        time.sleep(.15)
def install():
    capture('01-welcome')
    for stage in ['02-location','03-keyboard','04-disk']:
        key('alt-n',2)
        im=capture(stage)
    items=ocr(im)
    print('Partition page',words(items),flush=True)
    label=next(a for a in items if 'erase' in (a.get('text') or '').lower())
    click(im,int(label['left'])/2+8,(int(label['top'])+int(label['height'])/2)/2)
    time.sleep(2)
    capture('05-selected')
    key('alt-n',2)
    page=words(ocr(capture('06-users')))
    print('Users',page,flush=True)
    assert 'password' in page or 'your name' in page
    write('petaltest')
    for _ in range(3):key('tab')
    pwd='Qv7'+secrets.token_hex(8)+'mK'
    write(pwd)
    key('tab')
    write(pwd)
    time.sleep(1)
    capture('07-account')
    key('alt-n',2)
    summary=words(ocr(capture('08-summary')))
    print('Summary',summary,flush=True)
    assert 'password' not in summary and ('partition' in summary or 'vda' in summary)
    key('alt-i',1)
    capture('09-confirm')
    key('alt-i',3)
    for i in range(100):
        im=capture('10-progress')
        page=words(ocr(im))
        print('Installation',page[-470:],flush=True)
        if any(t in page for t in ('all done','has been installed','restart now','installation complete')):
            capture('11-complete')
            Path('vm-pass').write_text(pwd)
            return
        if any(t in page for t in ('installation failed','installation error','failed to','installation has failed','bad main script','raised an exception','error    ','installation cannot continue')):
            raise RuntimeError(page)
        key('shift',.1)
        time.sleep(7)
    raise RuntimeError('No finish screen')
def reboot():
    for i in range(80):
        time.sleep(3)
        im=capture('12-boot')
        t=words(ocr(im))
        print('Installed boot',t[:200],flush=True)
        if 'grub' in t or 'advanced options' in t: im.save('captures/grub.png')
        if i==1: im.save('captures/splash.png')
        if 'password' in t or 'petaltest' in t or ('desktop session' in t and 'plasma' in t):
            im.save('captures/13-login.png')
            write(Path('vm-pass').read_text())
            key('ret',20)
            t=words(ocr(capture('14-desktop')))
            print('Desktop',t,flush=True)
            if not any(k in t for k in ('welcome','outfit','control center')):
                # Inspect app startup failures only in this throwaway VM.
                key('ctrl-alt-t',4)
                for c in 'python /opt/natsuki/desktop/app.py welcome':
                    key({' ':'spc','/':'slash','.':'dot'}.get(c,c),.14)
                key('ret',5)
                capture('15-manual')
                raise RuntimeError('Missing first-login welcome')
            return
    raise RuntimeError('Login screen not detected')
if sys.argv[1]=='install': install()
else: reboot()
