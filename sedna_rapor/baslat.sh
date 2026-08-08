#!/bin/bash

# Sedna Rapor Dashboard Yönetim Betiği
# Port: 5090

RED='\033[0;31m'
GREEN='\033[0;32m'
NC='\033[0m' # No Color

show_status() {
    status_output=$(systemctl --user is-active sedna_rapor)
    if [ "$status_output" = "active" ]; then
        echo -e "Servis Durumu: ${GREEN}ÇALIŞIYOR (Active)${NC}"
        echo "Adres: http://localhost:5090"
    else
        echo -e "Servis Durumu: ${RED}DURDURULMUŞ (Inactive)${NC}"
    fi
}

case "$1" in
    start)
        echo "Servis başlatılıyor..."
        systemctl --user daemon-reload
        systemctl --user enable sedna_rapor
        systemctl --user start sedna_rapor
        sleep 2
        show_status
        ;;
    stop)
        echo "Servis durduruluyor..."
        systemctl --user stop sedna_rapor
        sleep 1
        show_status
        ;;
    restart)
        echo "Servis yeniden başlatılıyor..."
        systemctl --user daemon-reload
        systemctl --user restart sedna_rapor
        sleep 2
        show_status
        ;;
    status)
        show_status
        ;;
    log)
        echo "Canlı sistem günlükleri gösteriliyor (Çıkmak için Ctrl+C):"
        journalctl --user -u sedna_rapor -f
        ;;
    *)
        echo "Kullanım: $0 {start|stop|restart|status|log}"
        exit 1
        ;;
esac
