# run.py
from backend import create_app, socketio
from flask import render_template
from pathlib import Path
import os

app = create_app()

@app.route('/')
def index():
    return render_template('test.html')

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)