import json
import os
import logging
import time
import pyodbc
import pandas as pd
from datetime import datetime, timedelta
from dotenv import load_dotenv
from jinja2 import Environment, FileSystemLoader
import http.server
import socketserver
import threading
import queries as Q

# Setup Logging
logging.basicConfig(level=logging.INFO, format="[%(asctime)s] %(message)s", datefmt="%H:%M:%S")
log = logging.getLogger(__name__)

# Load Environment
load_dotenv()
CONN_STR = os.getenv("DB_CONNECTION_STRING")
PORT = int(os.getenv("PORT", 8082))
REFRESH_INTERVAL = int(os.getenv("REFRESH_INTERVAL", 300))

def get_conn():
    return pyodbc.connect(CONN_STR, timeout=10)

def fetch_data():
    log.info("Refreshing data from SQL...")
    try:
        conn = get_conn()
        rooms = Q.get_room_status(conn)
        shortages = Q.get_shortages(conn)
        stats = Q.get_daily_stats(conn)
        conn.close()
        
        return {
            "rooms": rooms.to_dict(orient="records"),
            "shortages": shortages.to_dict(orient="records"),
            "stats": stats.to_dict(),
            "updated_at": datetime.now().strftime("%d.%m.%Y %H:%M:%S")
        }
    except Exception as e:
        log.error(f"Error fetching data: {e}")
        return None

# Global data storage
cached_data = None

def update_loop():
    global cached_data
    while True:
        data = fetch_data()
        if data:
            cached_data = data
        time.sleep(REFRESH_INTERVAL)

def build_html(data):
    env = Environment(loader=FileSystemLoader('templates'))
    template = env.get_template('index.html')
    return template.render(data=data)

class DashboardHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            self.send_response(200)
            self.send_header("Content-type", "text/html; charset=utf-8")
            self.end_headers()
            html = build_html(cached_data)
            self.wfile.write(html.encode("utf-8"))
        else:
            super().do_GET()

def run_server():
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("", PORT), DashboardHandler) as httpd:
        log.info(f"Dashboard running at http://localhost:{PORT}")
        httpd.serve_forever()

if __name__ == "__main__":
    # Initial fetch
    cached_data = fetch_data()
    
    # Start update thread
    threading.Thread(target=update_loop, daemon=True).start()
    
    # Run server
    run_server()
