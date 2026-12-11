"""A deliberately separate chat surface. Never upload journal or monitoring data."""
import json
import random
from PySide6.QtCore import QUrl
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply
from PySide6.QtWidgets import QComboBox, QLineEdit, QPlainTextEdit, QPushButton, QLabel, QHBoxLayout
from engine import LINES

RULES = ('You are a fictional NatsukiArch desktop guide. Be friendly, lightly sarcastic, '
         'concise and age appropriate. You enjoy baking, manga and poetry. You cannot see '
         'the desktop or run commands. Never request secrets or claim to perform actions.')


def offline(prompt):
    s = prompt.casefold()
    for words, reply in [
        (('install','calamares'), 'Open Install NatsukiArch from the live session. Check the target disk carefully.'),
        (('update','pacman'), 'Open Natsuki Store and choose Check updates manually. Review the list first.'),
        (('outfit','school','casual'), 'Natsuki Settings, then Character. Pick a look and press Apply character.'),
        (('poem','poetry'), random.choice(LINES['poem'][1])),
        (('snack','cupcake'), random.choice(LINES['snack'][1])),
        (('hello','hi ','hey'), 'Hey! I have a spare volume of manga if you want a reading break.'),
        (('music','song'), 'You can turn on track reactions under Settings > Awareness.'),
        (('privacy','memory','diary'), 'Your diary stays local. You can edit or delete entries in Settings > Diary.')]:
        if any(word in s for word in words):
            return reply
    return 'Offline mode has a small script. Ask about outfits, updates, installation, cupcakes or a poem.'


def extract(payload):
    return '\n'.join(part['text'] for item in payload.get('output',[]) if item.get('type')=='message'
                     for part in item.get('content',[]) if part.get('type')=='output_text' and isinstance(part.get('text'),str))


class Chat:
    def __init__(self, owner, page, prefs):
        self.prefs = prefs
        self.net = QNetworkAccessManager(owner)
        self.provider = QComboBox()
        self.provider.addItems(['Offline dialogue','OpenAI API'])
        page.addWidget(self.provider)
        self.model = QLineEdit(prefs.value('model','gpt-4.1-mini'))
        self.model.setPlaceholderText('OpenAI model ID')
        self.key = QLineEdit()
        self.key.setEchoMode(QLineEdit.Password)
        self.key.setPlaceholderText('API key for this window only')
        self.note = QLabel()
        self.note.setWordWrap(True)
        for widget in [self.model,self.key,self.note]:
            page.addWidget(widget)
        self.history = QPlainTextEdit()
        self.history.setReadOnly(True)
        self.history.setMaximumBlockCount(300)
        self.history.setPlaceholderText('Ask for a poem or help with NatsukiArch.')
        page.addWidget(self.history)
        row = QHBoxLayout()
        page.addLayout(row)
        self.prompt = QLineEdit()
        self.prompt.setPlaceholderText('Write a message')
        self.prompt.setMaxLength(4000)
        self.send = QPushButton('Send')
        clear = QPushButton('Clear')
        for widget in [self.prompt,self.send,clear]:
            row.addWidget(widget)
        self.send.clicked.connect(self.submit)
        self.prompt.returnPressed.connect(self.submit)
        clear.clicked.connect(self.reset)
        self.provider.currentIndexChanged.connect(self.switch)
        self.reply = None
        self.switch()

    def reset(self):
        if self.reply:
            self.reply.abort()
        self.key.clear()
        self.prompt.clear()
        self.history.clear()

    def switch(self):
        online = bool(self.provider.currentIndex())
        self.model.setVisible(online)
        self.key.setVisible(online)
        if not online:
            self.key.clear()
        self.note.setText('Send transmits only this message and character instructions to OpenAI. API charges may apply. Never include secrets. The key stays in memory.' if online else 'Local scripted replies. No internet or API key needed. Chat clears when this window closes.')

    def submit(self):
        text = self.prompt.text().strip()
        if not text or self.reply:
            return
        model = self.model.text().strip()
        token = self.key.text().strip()
        if self.provider.currentIndex() and (not token or not model):
            self.history.appendPlainText('Enter a model and API key, or choose Offline dialogue.')
            return
        self.history.appendPlainText('You   '+text)
        self.prompt.clear()
        if not self.provider.currentIndex():
            self.history.appendPlainText('Natsuki   '+offline(text)+'\n')
            return
        self.prefs.setValue('model',model)
        request = QNetworkRequest(QUrl('https://api.openai.com/v1/responses'))
        request.setTransferTimeout(30000)
        request.setAttribute(QNetworkRequest.RedirectPolicyAttribute,QNetworkRequest.ManualRedirectPolicy)
        request.setRawHeader(b'Authorization',('Bearer '+token).encode())
        request.setRawHeader(b'Content-Type',b'application/json')
        body = dict(model=model,instructions=RULES,input=text,store=False,max_output_tokens=600)
        self.send.setEnabled(False)
        self.provider.setEnabled(False)
        self.reply = self.net.post(request,json.dumps(body).encode())
        self.reply.finished.connect(lambda:self.finish(text))

    def finish(self,text):
        r = self.reply
        self.reply = None
        self.send.setEnabled(True)
        self.provider.setEnabled(True)
        r.deleteLater()
        if r.error()==QNetworkReply.OperationCanceledError:
            return
        try:
            answer = extract(json.loads(bytes(r.readAll())))
        except (ValueError,TypeError,AttributeError,KeyError):
            answer = ''
        if not answer:
            status = r.attribute(QNetworkRequest.HttpStatusCodeAttribute) or 'connection error'
            answer = f'API unavailable ({status}). Offline reply: '+offline(text)
        self.history.appendPlainText('Natsuki   '+answer+'\n')
