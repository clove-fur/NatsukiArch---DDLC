import time
import sqlite3
import random

LEVELS = ['Stranger', 'Acquaintance', 'Friend', 'Close friend', 'Best friend']
LINES = {
    'hello': ('neutral', ['Ready to read?', 'I saved a page for you.']),
    'click': ('embarrassed', ['Hey! I was reading that.', 'What? Is there frosting on my face?']),
    'snack': ('happy', ['Strawberry frosting? Good choice!', 'Fine. That cupcake was excellent.']),
    'pat': ('embarrassed', ['H-hey! Careful with the hair clips.']),
    'drag': ('annoyed', ['A little warning next time!']),
    'sleep': ('sleepy', ['Bookmark in. Nap time.']),
    'wake': ('neutral', ['Where was I? Oh, chapter five.']),
    'idle': ('neutral', ['Poetry tip. Read it out loud.', 'One more chapter...']),
    'poem': ('happy', ['Pink paper, black ink. A tiny world between the lines.'])
}
FACES = {
    'casual': dict(neutral='Casual1', happy='Casual20', embarrassed='Casual21', annoyed='Casual22', sleepy='S7'),
    'school': dict(neutral='Y1', happy='Schoolt', embarrassed='Schoolu', annoyed='Schools', sleepy='Y6')
}


class Journal:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS state(id INTEGER PRIMARY KEY, score INTEGER, mood TEXT);
        INSERT OR IGNORE INTO state VALUES(1,0,'neutral');
        CREATE TABLE IF NOT EXISTS diary(id INTEGER PRIMARY KEY, stamp INTEGER, event TEXT, mood TEXT, line TEXT);
        """)

    def state(self):
        return self.db.execute('SELECT score,mood FROM state WHERE id=1').fetchone()

    def react(self, event, pack, remember=True, extra=''):
        mood, lines = LINES[event]
        score, previous = self.state()
        line = random.choice(lines)
        if event == 'hello':
            line = 'Club meeting today?' if pack == 'school' else 'Manga and cupcakes. Perfect.'
        if event == 'idle' and score >= 6:
            line = 'Want to trade poems? I finished mine.'
        if extra:
            line = extra
        new = min(12, score + int(event in ['snack', 'pat', 'click']))
        with self.db:
            self.db.execute('UPDATE state SET score=?,mood=? WHERE id=1', (new, mood))
            if remember:
                self.db.execute('INSERT INTO diary VALUES(NULL,?,?,?,?)', (int(time.time()), event, mood, line))
                if new // 3 != score // 3:
                    self.db.execute('INSERT INTO diary VALUES(NULL,?,?,?,?)', (int(time.time()), 'milestone', mood, LEVELS[new // 3]))
        return line

    def search(self, term):
        return self.db.execute("""SELECT id,datetime(stamp,'unixepoch','localtime'),event,mood,line
            FROM diary WHERE line LIKE ? OR event LIKE ? ORDER BY id DESC LIMIT 300""", ('%'+term+'%',)*2).fetchall()
