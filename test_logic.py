import pyodbc
from queries import get_shortages, get_room_types, get_future_occupancy
import os
from dotenv import load_dotenv

load_dotenv()
CONN_STR = os.getenv("DB_CONNECTION_STRING")

def test_shortages():
    conn = pyodbc.connect(CONN_STR)
    s = get_shortages(conn)
    print("--- Shortages Found ---")
    print(s)
    
    print("\n--- Occupancy Sample ---")
    occ = get_future_occupancy(conn)
    print(occ[occ['RoomTypeCode'].str.contains('CLUB', na=False)])
    
    print("\n--- Capacity Sample ---")
    caps = get_room_types(conn)
    print(caps[caps['RoomTypeCode'].str.contains('CLUB', na=False)])
    
    conn.close()

if __name__ == "__main__":
    test_shortages()
