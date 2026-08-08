import pandas as pd
from datetime import datetime, timedelta

# User's exact 111-room list for physical grid and capacity
ACTIVE_ROOMS = [
    '101','102','103','104','105','106','107','108','109','110','111','112','113','114','115','116','117','118','119','120',
    '121','122','123','124','125','126','127','128','129','130','131','132','133','134','201','202','203','204','205','206',
    '207','208','209','210','211','212','302','303','304','305','306','307','308','309','310','311','312','313','314','315',
    '316','317','318','319','320','321','322','323','324','325','326','327','328','329','330','331','332','333','334','335',
    '336','337','401','402','403','404','405','406','407','408','409','410','411','412','413','414','415','416','417','418',
    '419','420','421','422','423','424','701','702','703','704','705'
]

def get_room_status(conn):
    """
    Only show the 111 active rooms in the grid.
    """
    rooms_str = "','".join(ACTIVE_ROOMS)
    sql = f"""
    SELECT 
        Room, 
        RoomTypeCode, 
        Floor, 
        Block, 
        DirtyClean, 
        OccVac, 
        HkStatus
    FROM Room
    WHERE CompanyRecId = 1 AND Room IN ('{rooms_str}')
    ORDER BY Block, Floor, Room
    """
    return pd.read_sql(sql, conn)

def get_room_types(conn):
    """
    Calculates capacity based on the 111-room list.
    """
    SELLABLE_CAPACITY = {
        'JR SUIT S': 6, 
        'CLUB LV': 5, 
        'STD-SV': 11, 
        'STD-LVL': 13, 
        'STD SEA L': 10, 
        'STD SEA': 14, 
        'STD-SVL': 7, 
        'STD-LV': 32, 
        'SUIT': 7, 
        'CLUB SEA': 4, 
        'CLUB SV': 2
    }
    
    # Query RoomType to get the full names (Remarks)
    sql = "SELECT RoomTypeCode, Remark FROM RoomType WHERE Invisible = 0"
    df = pd.read_sql(sql, conn)
    df['RoomTypeCode'] = df['RoomTypeCode'].str.strip()
    
    result = []
    for _, row in df.iterrows():
        code = row['RoomTypeCode']
        if code in SELLABLE_CAPACITY:
            result.append({
                'RoomTypeCode': code,
                'Description': row['Remark'],
                'Capacity': SELLABLE_CAPACITY[code]
            })
    
    return pd.DataFrame(result)

def get_future_occupancy(conn, days=30):
    """
    Confirmed reservations per room type for the next X days.
    """
    start_dt = datetime.now()
    end_dt = start_dt + timedelta(days=days)
    
    start_str = start_dt.strftime('%Y%m%d')
    end_str = end_dt.strftime('%Y%m%d')
    
    sql = f"""
    SELECT 
        CAST(dd.StayDate AS DATE) as StayDate,
        dd.RoomType as RoomTypeCode,
        COUNT(dd.RecId) as Occupied
    FROM DailyDetail dd
    JOIN Reservation r ON r.RecId = dd.ReservationId
    WHERE dd.StayDate BETWEEN '{start_str}' AND '{end_str}'
      AND dd.Status != -1 AND r.Status != -1
    GROUP BY CAST(dd.StayDate AS DATE), dd.RoomType
    ORDER BY StayDate, RoomTypeCode
    """
    df = pd.read_sql(sql, conn)
    if not df.empty:
        df['RoomTypeCode'] = df['RoomTypeCode'].str.strip()
    return df

def get_daily_stats(conn):
    sql = """
    SELECT
        COUNT(CASE WHEN CAST(CheckinDate AS DATE) = CAST(GETDATE() AS DATE) THEN 1 END) as Arrivals,
        COUNT(CASE WHEN CAST(CheckOutDate AS DATE) = CAST(GETDATE() AS DATE) THEN 1 END) as Departures,
        COUNT(CASE WHEN CAST(GETDATE() AS DATE) BETWEEN CAST(CheckinDate AS DATE) AND CAST(DATEADD(day, -1, CheckOutDate) AS DATE) THEN 1 END) as InHouse
    FROM Reservation
    WHERE Status != -1
    """
    return pd.read_sql(sql, conn).iloc[0]

def get_stop_sales(conn, days=30):
    start_str = datetime.now().strftime('%Y%m%d')
    end_str = (datetime.now() + timedelta(days=days)).strftime('%Y%m%d')
    
    sql = f"""
    SELECT 
        CAST(sd.BeginDate AS DATE) as BeginDate,
        CAST(sd.EndDate AS DATE) as EndDate,
        srt.RoomType as RoomTypeCode,
        sd.Remark
    FROM StopSaleDate sd
    JOIN StopSaleRoomType srt ON srt.OwnerId = sd.RecId
    WHERE sd.BeginDate <= '{end_str}' AND sd.EndDate >= '{start_str}'
      AND sd.CompanyRecId = 1
    """
    df = pd.read_sql(sql, conn)
    if not df.empty:
        df['RoomTypeCode'] = df['RoomTypeCode'].str.strip()
    return df

def get_shortages(conn, days=30):
    caps = get_room_types(conn)
    occ = get_future_occupancy(conn, days)
    stop_sales = get_stop_sales(conn, days)
    
    # Merge and calculate numerical shortages
    df = pd.merge(occ, caps, on='RoomTypeCode', how='left')
    df['Capacity'] = df['Capacity'].fillna(0)
    df['Shortage'] = df['Occupied'] - df['Capacity']
    
    # Identify numerical shortages
    short_df = df[df['Shortage'] > 0].copy()
    short_df['Type'] = 'OVERBOOKING'
    
    # Identify manual stop sales
    stop_records = []
    for _, row in stop_sales.iterrows():
        curr = row['BeginDate']
        while curr <= row['EndDate']:
            stop_records.append({
                'StayDate': curr,
                'RoomTypeCode': row['RoomTypeCode'],
                'Occupied': 0,
                'Capacity': 0,
                'Shortage': 0,
                'Type': 'STOP SALE'
            })
            curr += timedelta(days=1)
    
    stop_df = pd.DataFrame(stop_records)
    
    if not stop_df.empty:
        combined = pd.concat([short_df, stop_df], ignore_index=True)
        combined = combined.sort_values('Type').drop_duplicates(subset=['StayDate', 'RoomTypeCode'], keep='first')
    else:
        combined = short_df
        
    return combined.sort_values(['StayDate', 'RoomTypeCode'])
