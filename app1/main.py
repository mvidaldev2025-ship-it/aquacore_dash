# C:\Aquacore_Dash\app1\main.py
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app
import webbrowser
import threading
import traceback


def abrir_navegador():
    webbrowser.open("http://127.0.0.1:8090/")

if __name__ == "__main__":
    threading.Timer(1, abrir_navegador).start()
    app.run(debug=True, port=8090, use_reloader=False)