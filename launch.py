import os
os.environ['MINTA_POSTGRES'] = '1'
import secrets
import subprocess
import sys
import webbrowser
from pathlib import Path
from time import sleep

def run(*args):
    subprocess.run(args, check=True)

key = Path('.key')
if not key.exists():
    key.write_text(secrets.token_hex(40))
if not Path('pgdata/PG_VERSION').exists():
    run('initdb','-D','pgdata','-U','minta','--pwfile=.key','-A','scram-sha-256',
        '--locale=C','-E','UTF8')
if subprocess.call(['pg_ctl','-D','pgdata','status']):
    run('pg_ctl','-D','pgdata','-l','postgres.log','-o','-p 55439 -h 127.0.0.1','-w','start')

import psycopg
with psycopg.connect(host='127.0.0.1', port=55439, user='minta', password=key.read_text(),
                     dbname='postgres', autocommit=True) as conn:
    if not conn.execute("SELECT 1 FROM pg_database WHERE datname='minta'").fetchone():
        conn.execute("CREATE DATABASE minta TEMPLATE template0 LOCALE_PROVIDER icu ICU_LOCALE 'ru'")

def manage(*args):
    run(sys.executable,'manage.py',*args)

manage('migrate')
manage('seed')
manage('check')
verified = Path('pgdata/verified.flag')
if '--test' in sys.argv or not verified.exists():
    manage('makemigrations', 'ledger', '--check', '--dry-run')
    manage('test', 'ledger', '--verbosity', '2')
    verified.touch()
if '--test' not in sys.argv:
    server = subprocess.Popen([sys.executable,'manage.py','runserver','127.0.0.1:8001','--noreload'])
    sleep(2)
    if server.poll() is None:
        webbrowser.open('http://127.0.0.1:8001/')
    server.wait()


