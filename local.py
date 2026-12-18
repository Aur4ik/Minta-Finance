import sys
import secrets
from pathlib import Path
from subprocess import run

key = Path('.key')
if not key.exists():
    key.write_text(secrets.token_hex(40))
Path('local.sqlite3').touch(exist_ok=True)
for command in ('migrate','seed','check'):
    run([sys.executable, 'manage.py', command], check=True)
if '--test' in sys.argv:
    run([sys.executable,'manage.py','test','ledger'],check=True)
else:
    import threading, webbrowser
    threading.Timer(2, webbrowser.open, ['http://127.0.0.1:8001/']).start()
    run([sys.executable,'manage.py','runserver','127.0.0.1:8001','--noreload'])
