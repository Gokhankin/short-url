import pyodbc
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()
CONN_STR = os.getenv("DB_CONNECTION_STRING")

def debug_merge():
    conn = pyodbc.connect(CONN_STR)
    
    # Caps
    caps = pd.read_sql("SELECT RoomTypeCode, COUNT(*) as Capacity FROM Room WHERE CompanyRecId = 1 GROUP BY RoomTypeCode", conn)
    print("--- Caps ---")
    print(caps[caps['RoomTypeCode'] == 'CLUB SV'])
    
    # Occ
    sql_occ = """
    SELECT dd.RoomType as RoomTypeCode, CAST(dd.StayDate AS DATE) as StayDate, COUNT(*) as Occupied
    FROM DailyDetail dd
    JOIN Reservation r ON r.RecId = dd.ReservationId
    WHERE dd.StayDate = '20260524' AND dd.RoomType = 'CLUB SV' AND dd.Status != -1 AND r.Status != -1
    GROUP BY dd.RoomType, dd.StayDate
    """
    occ = pd.read_sql(sql_occ, conn)
    print("\n--- Occ ---")
    print(occ)
    
    # Merge
    df = pd.merge(occ, caps, on='RoomTypeCode', how='left')
    print("\n--- Merged ---")
    print(df)
    
    df['Shortage'] = df['Occupied'] - df['Capacity']
    print("\n--- With Shortage ---")
    print(df)
    
    conn.close()

if __name__ == "__main__":
    debug_merge()
