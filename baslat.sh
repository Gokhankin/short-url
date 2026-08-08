#!/bin/bash
echo "[$(date +'%H:%M:%S')] Dashboard baslatiliyor..."

# Calisilan dizine git
cd "$(dirname "$0")"

# Eger port doluysa temizle
PID=$(lsof -t -i:8082)
if [ -n "$PID" ]; then
    echo "Eski dashboard sureci (PID: $PID) sonlandiriliyor..."
    kill -9 $PID
    sleep 1
fi

# Sanal ortami ve dashboard'u calistir
echo "Dashboard http://localhost:8082 adresinde aciliyor..."
../Sedna\ Dashboard/venv/bin/python3 short_dashboard.py
