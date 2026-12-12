"""Live-only graphical handoff. No disk operations are performed here."""
import os
from PySide6.QtCore import QLockFile
from pathlib import Path
import subprocess
import sys
from PySide6.QtCore import QProcess, QTimer, Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (QApplication,QWidget,QLabel,QHBoxLayout,QVBoxLayout,
                              QCheckBox,QComboBox,QPushButton,QPlainTextEdit)
ASSETS = Path(__file__).resolve().parents[1]/'assets'
DMI = Path('/sys/class/dmi/id/product_name')
SMOKE = DMI.is_file() and DMI.read_text().strip()=='NatsukiSmoke'
STATE = Path(os.environ.get('XDG_STATE_HOME',Path.home()/'.local/state'))/'natsuki'


class Installer(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('NatsukiArch | Installation options')
        self.resize(740,480)
        self.setStyleSheet("""
        QWidget {background:#fff5f8;color:#492036;font:14px "Inter"}
        QComboBox,QPlainTextEdit {background:white;border:1px solid #e8bfd2;border-radius:8px;padding:8px}
        QPushButton {background:#ac305f;color:white;font-weight:bold;border-radius:10px;padding:13px}
        QPushButton:disabled {background:#a37a91}
        """)
        row = QHBoxLayout(self)
        self.preview = QLabel()
        row.addWidget(self.preview)
        col = QVBoxLayout()
        col.setContentsMargins(0,20,20,20)
        col.setSpacing(12)
        row.addLayout(col,1)
        col.addWidget(QLabel('<h1>Install NatsukiArch</h1>Choose your starting outfit and offline apps.'))
        self.pack = QComboBox()
        self.pack.addItems(['Casual','School'])
        self.profile = QComboBox()
        self.profile.addItems(['Full desktop','Minimal Plasma','Custom applications'])
        col.addWidget(self.pack)
        col.addWidget(self.profile)
        self.apps = {}
        for app in ['firefox','kate','ark','gwenview','okular']:
            check = QCheckBox(app.title())
            check.setChecked(True)
            self.apps[app]=check
            col.addWidget(check)
        self.hint = QLabel()
        self.hint.setWordWrap(True)
        self.hint.setTextFormat(Qt.PlainText)
        col.addWidget(self.hint)
        self.details = QPlainTextEdit()
        self.details.setMaximumHeight(110)
        self.details.setReadOnly(True)
        self.details.hide()
        col.addWidget(self.details)
        self.start = QPushButton('Open Calamares')
        col.addWidget(self.start)
        self.proc = QProcess(self)
        self.proc.setProcessChannelMode(QProcess.MergedChannels)
        self.proc.readyReadStandardOutput.connect(self.read)
        self.proc.finished.connect(self.finished)
        self.proc.errorOccurred.connect(self.error)
        self.start.clicked.connect(self.open_installer)
        self.pack.currentIndexChanged.connect(self.render)
        self.profile.currentIndexChanged.connect(self.render)
        self.render()
        if SMOKE:
            print("VM picker initialized",flush=True)
            QTimer.singleShot(2000,self.open_installer)

    def render(self):
        image = 'casual/Casual20.webp' if self.pack.currentIndex()==0 else 'school/Schoolt.webp'
        self.preview.setPixmap(QPixmap(str(ASSETS/image)).scaledToHeight(320,Qt.SmoothTransformation))
        for check in self.apps.values():
            check.setVisible(self.profile.currentIndex()==2)
        self.hint.setText('Calamares will ask you to review the disk and confirm before installation.')

    def open_installer(self):
        STATE.mkdir(parents=True,exist_ok=True)
        self.log = STATE/'installer.log'
        self.log.write_text('')
        self.details.clear()
        if not os.environ.get('DISPLAY'):
            self.fail('XWayland display missing. Sign in to Plasma again.')
            return
        try:
            subprocess.run(['xhost','+si:localuser:root'],check=True,capture_output=True,timeout=10)
        except (OSError,subprocess.SubprocessError) as err:
            self.fail(str(err))
            return
        self.start.setEnabled(False)
        self.hint.setText('Verifying the offline system image. This can take a few minutes on USB. Calamares opens when the check passes.')
        mode = self.profile.currentIndex()
        choices = [name for name,check in self.apps.items() if mode==0 or (mode==2 and check.isChecked())]
        self.proc.start('/usr/bin/sudo',['-n','/usr/local/bin/natsuki-setup',self.pack.currentText().lower(),' '.join(choices)])

    def read(self):
        line = bytes(self.proc.readAllStandardOutput()).decode(errors='replace')
        with self.log.open('a') as f:
            f.write(line)
        self.details.appendPlainText(line)
        if SMOKE: print(line,flush=True)

    def fail(self,message):
        if SMOKE: print(message,flush=True)
        self.hint.setText(message+'  Log: '+str(self.log))
        self.details.show()
        self.details.appendPlainText(message)
        self.start.setEnabled(True)

    def error(self,err):
        if err==QProcess.FailedToStart:
            self.revoke()
            self.fail(self.proc.errorString())

    def revoke(self):
        subprocess.run(['xhost','-si:localuser:root'],capture_output=True,check=False)

    def finished(self,code,status):
        self.read()
        self.revoke()
        self.start.setEnabled(True)
        if code:
            self.fail('Calamares exited with code '+str(code)+'.')
        else:
            self.hint.setText('Calamares closed. You can reopen it below.')
            self.details.show()

    def closeEvent(self,event):
        if self.proc.state()!=QProcess.NotRunning:
            self.hint.setText('Close Calamares first. Keep this window open during installation.')
            event.ignore()
        else:
            event.accept()


if __name__=='__main__':
    app=QApplication(sys.argv)
    data=Path(os.environ.get('XDG_DATA_HOME',Path.home()/'.local/share'))/'natsuki'
    data.mkdir(parents=True,exist_ok=True,mode=0o700)
    lock=QLockFile(str(data/'installer.lock'))
    if not lock.tryLock(0):
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.information(None,'NatsukiArch','The installer is already open.')
        sys.exit(0)
    app.aboutToQuit.connect(lock.unlock)
    w=Installer()
    w.show()
    sys.exit(app.exec())
