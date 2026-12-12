import sys
import os
import subprocess
import shutil
import json
import random
from pathlib import Path
from PySide6.QtCore import Qt, QSize, QTimer, QSettings, QLockFile, QProcess
from PySide6.QtGui import QPixmap, QIcon, QAction
from PySide6.QtWidgets import (QApplication, QWidget, QLabel, QGridLayout, QPushButton, QVBoxLayout,
    QHBoxLayout, QComboBox, QCheckBox, QSlider, QListWidget, QLineEdit, QMenu,
    QMessageBox, QFileDialog, QInputDialog, QPlainTextEdit, QSystemTrayIcon, QTabWidget)
from engine import Journal, LEVELS, FACES
import psutil
from monitor import Monitor
from chat import Chat

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
DATA = Path(os.environ.get('XDG_DATA_HOME', Path.home()/'.local/share')) / 'natsuki'
DATA.mkdir(parents=True, exist_ok=True, mode=0o700)
prefs = QSettings(str(DATA/'settings.ini'), QSettings.IniFormat)
default_pack = Path("/etc/natsuki-outfit")
if not prefs.contains("pack"):
    try:
        outfit = default_pack.read_text().strip()
    except OSError:
        outfit = 'casual'
    if outfit in FACES:
        prefs.setValue("pack", outfit)
journal = Journal(DATA/'journal.db')
logo = str(ASSETS/'image(6).png')


def get(key, default):
    return prefs.value(key, default, type=type(default))


def launch(mode):
    subprocess.Popen([sys.executable, str(Path(__file__).resolve()), mode])


def button(layout, title, action):
    widget = QPushButton(title)
    widget.clicked.connect(lambda checked=False: action())
    layout.addWidget(widget)
    return widget


def toggle(layout, title, key, initial=False):
    check = QCheckBox(title)
    check.setChecked(get(key, initial))
    check.toggled.connect(lambda v: prefs.setValue(key, v))
    layout.addWidget(check)
    return check


def sprite(pack, name, size):
    pix = QPixmap(str(ASSETS/pack/(name+'.webp')))
    return pix.scaledToHeight(size, Qt.SmoothTransformation)


class Companion(QLabel):
    def __init__(self):
        super().__init__()
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setStyleSheet('background:transparent')
        self.bubble = QLabel(self)
        self.bubble.setStyleSheet('background:#fff5fa;color:#61213e;border:1px solid #e8a3c2;border-radius:12px;padding:8px')
        self.bubble.setWordWrap(True)
        self.bubble.hide()
        self.hide_bubble = QTimer(self, singleShot=True)
        self.hide_bubble.timeout.connect(self.bubble.hide)
        self.previous = None
        self.drag = None
        self.menu = QMenu()
        for title, event in [('Snack','snack'),('Headpat','pat'),('Sleep','sleep'),('Wake up','wake'),('Read a poem','poem')]:
            self.menu.addAction(title, lambda e=event: self.react(e))
        self.menu.addSeparator()
        self.menu.addAction('Show / hide', lambda: prefs.setValue('visible', not get('visible',True)))
        self.menu.addAction('AI Chat', lambda: launch('ai'))
        self.menu.addAction('Settings', lambda: launch('settings'))
        self.menu.addAction('Control Center', lambda: launch('control'))
        self.menu.addAction('Exit companion', QApplication.quit)
        self.tray = QSystemTrayIcon(QIcon(logo), self)
        self.tray.setContextMenu(self.menu)
        self.tray.show()
        self.refresh()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh)
        self.timer.start(900)
        self.idle = QTimer(self)
        self.idle.timeout.connect(self.tick)
        self.idle.start(60000)
        self.elapsed = 0
        self.monitor = Monitor()
        self.probes = QTimer(self)
        self.probes.timeout.connect(self.poll)
        self.probes.start(15000)
        self.bubble.setTextFormat(Qt.PlainText)

    def poll(self):
        if get('quiet',False) or journal.state()[1]=='sleepy' or not self.isVisible():
            return
        lines = self.monitor.poll(get)
        if lines:
            self.react('idle',lines[0])
        self.setToolTip('Right click for Natsuki Settings')

    def refresh(self):
        prefs.sync()
        mode = get('pack','casual')
        mood = journal.state()[1]
        size = get('size',265)
        face = get('face','') or FACES[mode][mood]
        top = get('top',True)
        installing = (DATA/'installer.lock').exists()
        state = (mode,face,size,top,get('x',-1),get('y',-1),get('visible',True) and not installing)
        self.setWindowOpacity(get('opacity',100)/100)
        if state == self.previous or self.drag is not None:
            return
        self.previous = state
        self.setWindowFlags(Qt.Tool | Qt.FramelessWindowHint | (Qt.WindowStaysOnTopHint if top else Qt.WindowStaysOnBottomHint))
        self.setPixmap(sprite(mode,face,size))
        self.setAlignment(Qt.AlignBottom | Qt.AlignHCenter)
        self.resize(max(size,245),size+65)
        self.bubble.setGeometry(5,2,self.width()-10,65)
        area = QApplication.primaryScreen().availableGeometry()
        x,y = state[4:6]
        self.move(max(area.left(),min(x if x!=-1 else area.right()-self.width(),area.right()-self.width())),
                  max(area.top(),min(y if y!=-1 else area.bottom()-self.height(),area.bottom()-self.height())))
        self.setVisible(state[-1])

    def react(self, event, extra=''):
        if event == 'poem' and journal.state()[0] < 6:
            self.setToolTip('Poems unlock at Friend')
            return
        line = journal.react(event,get('pack','casual'),get('memory',True) and not extra,extra)
        self.refresh()
        if get('quiet',False):
            return
        if get('bubbles',True):
            self.bubble.setText(line)
            self.bubble.show()
            self.hide_bubble.start(6500)
        if get('notifications',False):
            self.tray.showMessage('Natsuki',line)
        if get('voice',False) and shutil.which('espeak-ng'):
            QProcess.startDetached('espeak-ng',['--',line])

    def tick(self):
        if journal.state()[1]=='sleepy' or get('quiet',False) or not self.isVisible():
            return
        self.elapsed += 1
        if self.elapsed < get('minutes',12):
            return
        self.elapsed = 0
        if get('idle',True):
            self.react('idle')

    def contextMenuEvent(self,event):
        self.menu.popup(event.globalPos())

    def mousePressEvent(self,event):
        if event.button()==Qt.LeftButton:
            self.drag = event.globalPosition().toPoint()
            self.origin = self.pos()

    def mouseMoveEvent(self,event):
        if self.drag is not None:
            self.move(self.origin+event.globalPosition().toPoint()-self.drag)

    def mouseReleaseEvent(self,event):
        if self.drag is None:
            return
        self.drag = None
        if (self.pos()-self.origin).manhattanLength()>5:
            prefs.setValue('x',self.x())
            prefs.setValue('y',self.y())
            self.react('drag')
        else:
            self.react('wake' if journal.state()[1]=='sleepy' else 'click')


class Window(QWidget):
    def __init__(self,mode):
        super().__init__()
        self.setWindowTitle('Natsuki ' + mode.title())
        self.resize(820,610)
        self.setStyleSheet("""
        QWidget {background:#fffbfc;color:#38283e;font: 14px "Inter"}
        QLabel {background:transparent}
        QPushButton[card="true"] {text-align:left;padding:14px;border:1px solid #ecdae3;border-radius:14px;font-weight:600;background:white}
        QPushButton[card="true"]:hover {color:#852751;background:#ffe5ef}
        QPushButton[primary="true"] {background:#9e295f;color:white;font-weight:600;border-radius:12px;padding:12px}
        QPushButton[primary="true"]:hover {background:#79234f}
        QTabBar::tab:!selected {background:#fbf0f5;border:0;color:#74536a}
        QTabWidget::tab-bar {left:8px}
        QTabWidget::pane {border:1px solid #edcfda;border-radius:12px;padding:10px}
        QTabBar::tab {margin-right:3px}
        QSlider::groove:horizontal {background:#efd1dd;height:6px;border-radius:3px}
        QSlider::sub-page:horizontal {background:#c6457f;border-radius:3px}
        QSlider::handle:horizontal {background:#aa295f;width:16px;margin:-5px 0;border-radius:8px}
        QCheckBox {spacing:10px;padding:4px}
        QPushButton:pressed {background:#82224e;color:white}
        QPushButton,QComboBox,QLineEdit,QTabBar::tab {background:white;border:1px solid #eac5d6;padding:8px;border-radius:7px}
        QPushButton:hover,QTabBar::tab:selected {background:#a62a60;color:white}
        QListWidget,QPlainTextEdit {background:white;border:1px solid #eac5d6}
        """)
        self.main = QVBoxLayout(self)
        self.main.setContentsMargins(22,16,22,22)
        self.main.setSpacing(14)
        header = QHBoxLayout()
        self.main.addLayout(header)
        icon = QLabel()
        icon.setPixmap(QPixmap(logo).scaledToHeight(54,Qt.SmoothTransformation))
        header.addWidget(icon)
        display = {'ai':'AI Chat','control':'Control Center'}.get(mode,mode.title())
        header.addWidget(QLabel('<span style="font-size:11px;color:#a52c64;letter-spacing:2px">NATSUKIARCH</span><br><span style="font-size:22px;font-weight:700">'+display+'</span>'),1)
        header.addWidget(QLabel('<span style="color:#955476">Afterglow</span>'))
        self.tabs = QTabWidget()
        self.main.addWidget(self.tabs)
        getattr(self,mode)()

    def page(self, name):
        w = QWidget()
        self.tabs.addTab(w,name)
        return QVBoxLayout(w)

    def settings(self):
        layout = self.page('Character')
        pack, face, preview = QComboBox(),QComboBox(),QLabel()
        pack.addItems(['casual','school'])
        pack.setCurrentText(get('pack','casual'))
        preview.setAlignment(Qt.AlignCenter)
        for widget in [preview,pack,face]:
            layout.addWidget(widget)

        def render():
            name = face.currentData() or FACES[pack.currentText()]['neutral']
            preview.setPixmap(sprite(pack.currentText(),name,240))

        def fill():
            face.clear()
            face.addItem('Automatic expressions','')
            for path in sorted((ASSETS/pack.currentText()).glob('*.webp')):
                face.addItem(path.stem,path.stem)
            face.setCurrentIndex(max(0,face.findData(get('face',''))))
            render()

        def apply():
            if pack.currentText()!=get('pack','casual'):
                if QMessageBox.question(self,'Change outfit','Switch packs and keep your journal?')!=QMessageBox.Yes:
                    return
            prefs.setValue('face',face.currentData())
            prefs.setValue('pack',pack.currentText())
            prefs.sync()
            launch('companion')

        pack.currentIndexChanged.connect(fill)
        face.currentIndexChanged.connect(render)
        fill()
        button(layout,'Apply character',apply)
        appearance = self.page('Appearance')
        wallpapers = QHBoxLayout()
        appearance.addLayout(wallpapers)
        for key,title in [('Afterglow','Afterglow  /  Evening'),('PetalHour','Petal Hour  /  Day')]:
            path = '/usr/share/wallpapers/'+key+'.png'
            choose = button(wallpapers,title,lambda p=path:QProcess.startDetached('plasma-apply-wallpaperimage',[p]))
            choose.setIcon(QIcon(path))
            choose.setIconSize(QSize(96,54))
            choose.setEnabled(Path(path).exists())
        for title,key,low,high,default in [('Height','size',160,600,265),('Opacity','opacity',30,100,100),('Minutes between comments','minutes',1,60,12)]:
            label = QLabel(title+'  '+str(get(key,default)))
            appearance.addWidget(label)
            slider = QSlider(Qt.Horizontal)
            slider.setRange(low,high)
            slider.setValue(get(key,default))
            slider.valueChanged.connect(lambda v,k=key,l=label,t=title:(prefs.setValue(k,v),l.setText(t+'  '+str(v))))
            appearance.addWidget(slider)
        toggle(appearance,'Visible','visible',True)
        toggle(appearance,'Keep above windows','top',True)
        button(appearance,'Reset position',lambda:(prefs.remove('x'),prefs.remove('y')))
        behaviour = self.page('Behaviour')
        for title,key,default in [('Launch at login','startup',True),('Do not disturb','quiet',False),('Speech bubbles','bubbles',True),('Desktop notifications','notifications',False),('Voice via eSpeak','voice',False),('Idle dialogue','idle',True),('Battery, disk and RAM alerts','monitor',False),('Record diary entries','memory',True)]:
            toggle(behaviour,title,key,default)
        behaviour.addWidget(QLabel('Friendship: '+LEVELS[journal.state()[0]//3]+'   /   Poems unlock at Friend'))
        button(behaviour,'Launch companion',lambda:launch('companion'))
        awareness = self.page('Awareness')
        awareness.addWidget(QLabel('Optional local checks every 15 seconds. Event messages stay out of the diary.'))
        for label,key in [('Network and Wi-Fi changes','network'),('Current track title via playerctl','music'),('Firefox, Kate, Konsole, Dolphin, Steam and VLC launches','apps'),('Pacman log changes','transactions')]:
            toggle(awareness,label,key)
        awareness.addStretch()
        self.ai()
        self.diary()

    def ai(self):
        self.chat = Chat(self,self.page('AI Chat'),prefs)

    def diary(self):
        page = self.page('Diary')
        query, entries = QLineEdit(),QListWidget()
        query.setPlaceholderText('Search recent matches')
        page.addWidget(query)
        page.addWidget(entries)
        def reload():
            entries.clear()
            self.rows = journal.search(query.text())
            for row in self.rows:
                entries.addItem('  /  '.join(row[1:]))
        def edit(delete=False):
            if entries.currentRow()<0:
                return
            row = self.rows[entries.currentRow()]
            with journal.db:
                if delete:
                    if QMessageBox.question(self,'Delete','Delete this entry?')==QMessageBox.Yes:
                        journal.db.execute('DELETE FROM diary WHERE id=?',(row[0],))
                else:
                    value,ok = QInputDialog.getText(self,'Edit','Entry',text=row[-1])
                    if ok:
                        journal.db.execute('UPDATE diary SET line=? WHERE id=?',(value,row[0]))
            reload()
        def export():
            name,_ = QFileDialog.getSaveFileName(self,'Export diary','diary.json')
            if name:
                Path(name).write_text(json.dumps(journal.db.execute('SELECT * FROM diary').fetchall(),indent=2))
        query.textChanged.connect(reload)
        for label,action in [('Refresh',reload),('Edit',edit),('Delete',lambda:edit(True)),('Export JSON',export)]:
            button(page,label,action)
        reload()

    def control(self):
        page = self.page('Home')
        page.setSpacing(12)
        banner = QLabel()
        banner.setFixedHeight(132)
        banner.setStyleSheet("background:qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #281f44,stop:0.62 #6c3e6e,stop:1 #cd6695);border-radius:16px;")
        title = QLabel('<span style="font-size:11px;color:#ffd2df">LITERATURE CLUB</span><br><span style="font-weight:700;font-size:26px;color:white">Make it yours.</span><br><span style="color:#ffe7f3">Your desktop, character and system tools.</span>',banner)
        title.setGeometry(24,16,450,100)
        title.setStyleSheet('background:transparent')
        portrait = QLabel(banner)
        portrait.setStyleSheet('background:transparent')
        portrait.setPixmap(sprite('school','Schoolt',274))
        portrait.setGeometry(0,-29,274,274)
        banner.resizeEvent=lambda event:portrait.move(event.size().width()-270,-29)
        page.addWidget(banner)
        if Path('/usr/local/bin/natsuki-install').exists():
            button(page,'Install NatsukiArch',lambda:QProcess.startDetached('/usr/local/bin/natsuki-install',[])).setProperty('primary',True)
        grid=QGridLayout()
        grid.setSpacing(10)
        page.addLayout(grid)
        for index,(title,mode) in enumerate([('AI Chat','ai'),('Character and appearance','settings'),('Store and updates','store'),('Diagnostics','diagnostics'),('Character packs','marketplace'),('KDE System Settings','systemsettings')]):
            card=QPushButton('  '+title)
            card.setProperty('card',True)
            card.setIcon(QIcon.fromTheme('natsuki-'+mode if mode!='systemsettings' else mode,QIcon(logo)))
            card.setIconSize(QSize(36,36))
            card.clicked.connect(lambda checked=False,m=mode:launch(m) if m!='systemsettings' else QProcess.startDetached(m,[]))
            grid.addWidget(card,index//2,index%2)
        page.addStretch()
        info = self.page('System')
        for title,value in [('Kernel',os.uname().release),('CPU threads',os.cpu_count()),('RAM',f'{psutil.virtual_memory().total/2**30:.1f} GiB'),('Disk free',f'{psutil.disk_usage("/").free/2**30:.1f} GiB')]:
            info.addWidget(QLabel(f'{title}   {value}'))
        info.addStretch()

    def welcome(self):
        page = self.page('Welcome')
        picture = QLabel()
        picture.setPixmap(sprite(get('pack','casual'),'Y1' if get('pack','casual')=='school' else 'Casual1',220))
        picture.setAlignment(Qt.AlignCenter)
        page.addWidget(picture)
        page.addWidget(QLabel('Welcome to NatsukiArch! Right-click my sprite to change outfits or take a break.\nOpen Control Center for diagnostics and the Pacman store. Updates are manual.'))
        button(page,'Choose outfit and privacy settings',lambda:launch('settings'))
        button(page,'Natsuki AI Chat',lambda:launch('ai'))
        button(page,'Explore Control Center',lambda:launch('control'))
        button(page,'Finish or skip',lambda:(prefs.setValue('welcomed',True),self.close()))

    def marketplace(self):
        page = self.page('Installed packs')
        page.addWidget(QLabel('Local catalogue   /   version 1   /   NatsukiArch\nSelect a pack to preview it in Settings.'))
        for mode in ['casual','school']:
            page.addWidget(QLabel(f'{mode.title()}   /   {len(list((ASSETS/mode).glob("*.webp")))} images'))
            button(page,'Browse '+mode,lambda m=mode:launch('settings-'+m))
        button(page,'KDE appearance',lambda:QProcess.startDetached('systemsettings',['kcm_colors']))
        page.addStretch()

    def diagnostics(self):
        page = self.page('System logs')
        controls = QHBoxLayout()
        page.addLayout(controls)
        for label,cmd in [('Boot',['journalctl','-b','-p','warning','-n','250','--no-pager']),('Services',['systemctl','--failed','--no-pager']),('Network',['nmcli','device','status']),('Packages',['pacman','-Dk']),('Disks',['lsblk','-f'])]:
            button(controls,label,lambda c=cmd:self.run(c))
        search = QLineEdit()
        search.setPlaceholderText('Find text and press Enter')
        page.addWidget(search)
        self.console(page)
        search.returnPressed.connect(lambda:self.output.find(search.text()))
        page.addWidget(QLabel('Read-only checks. Review the original error before attempting repairs.'))

    def console(self,page):
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.output.setMaximumBlockCount(4000)
        page.addWidget(self.output)
        self.proc = QProcess(self)
        self.proc.setProcessChannelMode(QProcess.MergedChannels)
        self.proc.readyReadStandardOutput.connect(self.receive)
        self.proc.errorOccurred.connect(lambda:self.output.appendPlainText(self.proc.errorString()))
        self.proc.finished.connect(lambda code:self.output.appendPlainText(f'Exit status {code}'))

    def receive(self):
        self.output.appendPlainText(bytes(self.proc.readAllStandardOutput()).decode(errors='replace'))

    def run(self,cmd):
        if self.proc.state()!=QProcess.NotRunning:
            return
        self.output.setPlainText(' '.join(cmd))
        self.proc.start(cmd[0],cmd[1:])

    def store(self):
        page = self.page('Official repositories')
        search = QLineEdit()
        search.setPlaceholderText('Package name or keyword, then press Enter')
        page.addWidget(search)
        packages = QListWidget()
        page.addWidget(packages)
        def browse():
            if not shutil.which('pacman'):
                self.output.setPlainText('Pacman is available on Arch Linux.')
                return
            result = subprocess.run(['pacman','-Sl'],capture_output=True,text=True)
            packages.clear()
            for row in result.stdout.splitlines():
                parts = row.split()
                if len(parts)>=3 and parts[0] in ('core','extra','multilib') and search.text().lower() in parts[1]:
                    packages.addItem(row)
            self.output.setPlainText(result.stderr or f'{packages.count()} results from the local sync database')
        def change(op):
            item = packages.currentItem()
            if op!='-Syu' and not item:
                return
            args = [op] if op=='-Syu' else [op,'--',item.text().split()[1]]
            if op=='-Si':
                self.run(['pacman']+args)
                return
            if QMessageBox.question(self,'Review transaction','Open a terminal to review sudo pacman '+' '.join(args)+'?')==QMessageBox.Yes:
                QProcess.startDetached('konsole',['--hold','-e','sudo','pacman']+args)
        row = QHBoxLayout()
        page.addLayout(row)
        button(row,'Browse',browse)
        search.returnPressed.connect(browse)
        for label,op in [('Info','-Si'),('Install','-S'),('Remove','-R'),('Upgrade','-Syu')]:
            button(row,label,lambda op=op:change(op))
        button(page,'Check updates manually',lambda:self.run(['checkupdates']))
        button(page,'Transaction history',lambda:self.run(['tail','-n','150','/var/log/pacman.log']))
        self.console(page)


def main():
    if sys.argv[1:2] in (['companion'],['autostart']) and os.getenv('DISPLAY'):
        os.environ['QT_QPA_PLATFORM']='xcb'
    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon(logo))
    mode = sys.argv[1] if len(sys.argv)>1 else 'control'
    if mode in ('companion','autostart'):
        if mode=='autostart' and not get('startup',True):
            return 0
        lock = QLockFile(str(DATA/'companion.lock'))
        if not lock.tryLock(0):
            return 0
        app.setQuitOnLastWindowClosed(False)
        window = Companion()
        if journal.state()[1]!='sleepy':
            previous = journal.state()[1]
            window.react('hello')
            with journal.db:
                journal.db.execute('UPDATE state SET mood=? WHERE id=1',(previous,))
            window.refresh()
    else:
        if mode=='firstboot' and get('welcomed',False):
            return 0
        if mode=='firstboot':
            mode = 'welcome'
        mode,_,pack = mode.partition('-')
        if mode not in ('ai','settings','welcome','diagnostics','control','marketplace','store'):
            return 2
        window = Window(mode)
        if mode=='settings' and pack in FACES:
            window.tabs.widget(0).findChild(QComboBox).setCurrentText(pack)
        window.show()
    return app.exec()


if __name__=='__main__':
    sys.exit(main())
