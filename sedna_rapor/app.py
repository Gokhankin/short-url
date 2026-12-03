import os
from dotenv import load_dotenv
env_file_path = os.path.join(os.path.dirname(__file__), '.env')
if os.path.exists(env_file_path):
    load_dotenv(env_file_path)
else:
    load_dotenv()

import io
import re
import datetime
import pyodbc
import pandas as pd
import zipfile
from flask import Flask, render_template, request, Response, jsonify, send_file
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

app = Flask(__name__)

import sys as _sys
if '/home/society' not in _sys.path: _sys.path.insert(0, '/home/society')
import adakoy_auth_guard as _auth_guard
_auth_guard.protect_flask_app(app)

# Sedna SQL Connection Configuration
DB_CONFIG = {
    'server': os.getenv('DB_HOST', '192.168.0.41'),
    'database': 'SednaAdakoy',
    'username': 'sa'
}

def get_db():
    passwords = ["ClubAdakoy2022!", "ClubAdakoy2018!", "Ad!!2018!!"]
    drivers = ["{ODBC Driver 18 for SQL Server}", "{ODBC Driver 17 for SQL Server}", "{SQL Server}"]
    
    for pwd in passwords:
        for drv in drivers:
            try:
                cs = f"DRIVER={drv};SERVER={DB_CONFIG['server']},1433;DATABASE={DB_CONFIG['database']};UID={DB_CONFIG['username']};PWD={pwd};TrustServerCertificate=yes;Encrypt=no;"
                conn = pyodbc.connect(cs, timeout=3)
                return conn
            except Exception as e:
                continue
    return None

def style_excel_sheet(ws):
    """
    Excel tablosunda arka plan süslemesi, renk, font veya kenarlık özelleştirmesi yapılmaz.
    Yalnızca standart ızgara çizgileri (grid lines) aktif edilir ve sütun genişlikleri 
    verilerin sığması için otomatik ayarlanır.
    """
    # Izgara çizgilerini aktif et
    ws.views.sheetView[0].showGridLines = True
    
    # Sütun genişliklerini otomatik ayarla
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            val_str = str(cell.value or "")
            lines = val_str.split("\n")
            for line in lines:
                if len(line) > max_len:
                    max_len = len(line)
        ws.column_dimensions[col_letter].width = max(max_len + 3, 12)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/export', methods=['GET', 'POST'])
def export_report():
    report_id = request.values.get('report_id')
    start_date_str = request.values.get('start_date', '2026-01-01')
    end_date_str = request.values.get('end_date', '2026-12-31')
    
    conn = get_db()
    if not conn:
        return "Sedna SQL veritabanına bağlanılamadı!", 500
        
    try:
        cursor = conn.cursor()
        
        # Parse Dates
        start_date = datetime.datetime.strptime(start_date_str, "%Y-%m-%d")
        end_date = datetime.datetime.strptime(end_date_str, "%Y-%m-%d")
        
        df_sheets = {} # Dictionary of sheet_name -> DataFrame
        file_name_prefix = "Sedna_Rapor"
        
        # 1. Room Type Forecast Raporu (Code: 11001)
        if report_id == '11001':
            file_name_prefix = "Room_Type_Forecast"
            query = "EXEC dbo.[0101003_RoomTypeForecastAnalysis_OR] ?, ?, 1, '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', 0, 0, 0, 0, 0, -1, -1, -1, 0, 0"
            cursor.execute(query, (start_date, end_date))
            columns = [col[0] for col in cursor.description]
            rows = cursor.fetchall()
            df = pd.DataFrame.from_records([list(r) for r in rows], columns=columns)
            df_sheets["Room Type Forecast"] = df
            
        # 2. General Forecast Analys (Code: 101001)
        elif report_id == '101001':
            file_name_prefix = "General_Forecast_Analysis"
            query = "EXEC dbo.[0101001_GeneralForecastAnalysis_OR] ?, ?, 1, '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', 0, 0, 0, 0, 0, -1, -1, -1, 0, ''"
            cursor.execute(query, (start_date, end_date))
            columns = [col[0] for col in cursor.description]
            rows = cursor.fetchall()
            df = pd.DataFrame.from_records([list(r) for r in rows], columns=columns)
            df_sheets["General Forecast"] = df
            
        # 3. Cancel Reservation Report (Code: 445)
        elif report_id == '445':
            file_name_prefix = "Cancel_Reservation_Report"
            query = "EXEC dbo.[0201002_CancelReservationReport] '2015-01-01', '2030-12-31', ?, ?, '2015-01-01', '2030-12-31', '2015-01-01', '2030-12-31', 1, '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', 'Cancelled', '', '', '', '', '', 0, 0, '', 0, ''"
            cursor.execute(query, (start_date, end_date))
            columns = [col[0] for col in cursor.description]
            rows = cursor.fetchall()
            df = pd.DataFrame.from_records([list(r) for r in rows], columns=columns)
            
            # Exclude COMP agencies and test/dummy guests like Adil Tola
            if not df.empty:
                if 'AgencyCode' in df.columns:
                    df = df[~df['AgencyCode'].astype(str).str.upper().str.contains('COMP', na=False)]
                
                exclude_names = ['AAA', 'TOLA', 'TEST', 'UNUSED', 'DUMMY', 'BLOK', 'ADIL']
                for name in exclude_names:
                    if 'Lastname1' in df.columns:
                        df = df[~df['Lastname1'].astype(str).str.upper().str.contains(name, na=False)]
                    if 'Firstname1' in df.columns:
                        df = df[~df['Firstname1'].astype(str).str.upper().str.contains(name, na=False)]
                        
            df_sheets["Cancelled Reservations"] = df
            
        # 4. Nationality Forecast Analysis (Code: 0101005)
        elif report_id == '0101005':
            file_name_prefix = "Nationality_Forecast"
            query = "EXEC dbo.[0101005_NationalityForecastAnalysis_OR] ?, ?, 1, '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', 0, 0, 0, 0, 0, -1, -1, -1, 0, ''"
            cursor.execute(query, (start_date, end_date))
            columns = [col[0] for col in cursor.description]
            rows = cursor.fetchall()
            df = pd.DataFrame.from_records([list(r) for r in rows], columns=columns)
            df_sheets["Nationality Forecast"] = df
            
        # 5. Board Type Forecast Only Reservation (Code: 0101006)
        elif report_id == '0101006':
            file_name_prefix = "Board_Type_Forecast"
            query = "EXEC dbo.[0101006_BoardTypeForecastAnalysis_OR] ?, ?, 1, '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', 0, 0, 0, 0, 0, -1, -1, -1, 0"
            cursor.execute(query, (start_date, end_date))
            columns = [col[0] for col in cursor.description]
            rows = cursor.fetchall()
            df = pd.DataFrame.from_records([list(r) for r in rows], columns=columns)
            df_sheets["Board Type Forecast"] = df
            
        # 6 & 7. Accommodation Analysis Report (Code: 0103901)
        elif report_id == '0103901_agency' or report_id == '0103901_board':
            file_name_prefix = "Accommodation_Analysis"
            query = "EXEC dbo.[0103901_AccommodationAnalysis] 'This Period', '2015-01-01', '2030-12-31', '2015-01-01', '2030-12-31', '2015-01-01', '2030-12-31', '2015-01-01', '2030-12-31', ?, ?, 1, '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', 0, 0, '', '', 0, '', 0, 0, 0, '', 0, 0, '', '', '', ''"
            cursor.execute(query, (start_date, end_date))
            columns = [col[0] for col in cursor.description]
            rows = cursor.fetchall()
            df_raw = pd.DataFrame.from_records([list(r) for r in rows], columns=columns)
            
            # Dynamically perform group by and aggregation for clean reports
            # Check actual columns returned from Sedna to perform safe mapping
            agency_col = next((c for c in df_raw.columns if 'AGENCY' in c.upper() or 'ACENTE' in c.upper()), None)
            board_col = next((c for c in df_raw.columns if 'BOARD' in c.upper() or 'PANSIYON' in c.upper()), None)
            pax_col = next((c for c in df_raw.columns if 'PAX' in c.upper() or 'KISI' in c.upper() or 'ADULT' in c.upper()), None)
            room_col = next((c for c in df_raw.columns if 'ROOM' in c.upper() or 'ODA' in c.upper()), None)
            price_col = next((c for c in df_raw.columns if 'PRICE' in c.upper() or 'REV' in c.upper() or 'TUTAR' in c.upper() or 'EUR' in c.upper() or 'TL' in c.upper()), None)
            
            # Fallback mappings if not found
            if not agency_col: agency_col = df_raw.columns[0]
            if not board_col: board_col = df_raw.columns[min(1, len(df_raw.columns)-1)]
            
            # Accommodation Summary Sheet
            df_sheets["Raw Data"] = df_raw
            
            if report_id == '0103901_agency':
                # Group by Agency
                agg_dict = {}
                if room_col: agg_dict[room_col] = 'sum'
                if pax_col: agg_dict[pax_col] = 'sum'
                if price_col: agg_dict[price_col] = 'sum'
                
                if agg_dict:
                    df_grouped = df_raw.groupby(agency_col).agg(agg_dict).reset_index()
                    # Add total row
                    totals = {agency_col: 'GENEL TOPLAM'}
                    for col, metric in agg_dict.items():
                        totals[col] = df_grouped[col].sum()
                    df_grouped = pd.concat([df_grouped, pd.DataFrame([totals])], ignore_index=True)
                    df_sheets["Acente Bazinda Analiz"] = df_grouped
                else:
                    df_sheets["Acente Bazinda Analiz"] = df_raw
            else:
                # Group by Agency and Board
                agg_dict = {}
                if room_col: agg_dict[room_col] = 'sum'
                if pax_col: agg_dict[pax_col] = 'sum'
                if price_col: agg_dict[price_col] = 'sum'
                
                if agg_dict:
                    df_grouped = df_raw.groupby([agency_col, board_col]).agg(agg_dict).reset_index()
                    # Add total row
                    totals = {agency_col: 'GENEL TOPLAM', board_col: ''}
                    for col, metric in agg_dict.items():
                        totals[col] = df_grouped[col].sum()
                    df_grouped = pd.concat([df_grouped, pd.DataFrame([totals])], ignore_index=True)
                    df_sheets["Acente ve Pansiyon Analiz"] = df_grouped
                else:
                    df_sheets["Acente ve Pansiyon Analiz"] = df_raw
                    
        # 8. Department Revenue Tax Detail Report (Code: 03011007)
        elif report_id == '03011007':
            file_name_prefix = "Department_Revenue_Tax"
            # Since this is a daily report stored procedure, loop dates to construct a multi-day dataset
            delta = end_date - start_date
            all_dfs = []
            
            # Loop max 31 days to protect execution from excessive timeouts
            days_to_run = min(delta.days + 1, 31)
            for i in range(days_to_run):
                current_run_date = start_date + datetime.timedelta(days=i)
                query = "EXEC dbo.[0301007_DepartmentRevenueTaxDetailReport] 1, '', ?, 0, 0, 'EUR', ''"
                cursor.execute(query, (current_run_date,))
                columns = [col[0] for col in cursor.description]
                rows = cursor.fetchall()
                if rows:
                    day_df = pd.DataFrame.from_records([list(r) for r in rows], columns=columns)
                    day_df.insert(0, "Rapor Tarihi", current_run_date.strftime("%Y-%m-%d"))
                    all_dfs.append(day_df)
                    
            if all_dfs:
                df = pd.concat(all_dfs, ignore_index=True)
                df_sheets["Department Revenue Tax"] = df
            else:
                # Return empty frame
                df_sheets["Department Revenue Tax"] = pd.DataFrame(columns=["Status", "Message"], data=[["Empty", "Secilen tarihlerde veri bulunamadi."]])

        # Generate Styled Excel workbook in-memory
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            for sheet_name, df_data in df_sheets.items():
                df_data.to_excel(writer, sheet_name=sheet_name, index=False)
                
            # Grab the workbook to apply styling
            workbook = writer.book
            for sheet_name in df_sheets.keys():
                worksheet = workbook[sheet_name]
                style_excel_sheet(worksheet)
                
        output.seek(0)
        conn.close()
        
        # Download response
        date_stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
        download_name = f"{file_name_prefix}_{date_stamp}.xlsx"
        
        return send_file(
            output,
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            as_attachment=True,
            download_name=download_name
        )
        
    except Exception as e:
        if conn: conn.close()
        return f"Rapor oluşturulurken hata meydana geldi: {str(e)}", 500

@app.route('/export_all', methods=['GET', 'POST'])
def export_all():
    start_date_str = request.values.get('start_date', '2026-01-01')
    end_date_str = request.values.get('end_date', '2026-12-31')
    
    reports = [
        ('11001', 'Room_Type_Forecast.xlsx'),
        ('101001', 'General_Forecast_Analysis.xlsx'),
        ('445', 'Cancel_Reservation_Report.xlsx'),
        ('0101005', 'Nationality_Forecast.xlsx'),
        ('0101006', 'Board_Type_Forecast.xlsx'),
        ('0103901_agency', 'Accommodation_Analysis_Agency.xlsx'),
        ('0103901_board', 'Accommodation_Analysis_Agency_Board.xlsx'),
        ('03011007', 'Department_Revenue_Tax.xlsx')
    ]
    
    conn = get_db()
    if not conn:
        return "Sedna SQL veritabanına bağlanılamadı!", 500
        
    try:
        cursor = conn.cursor()
        start_date = datetime.datetime.strptime(start_date_str, "%Y-%m-%d")
        end_date = datetime.datetime.strptime(end_date_str, "%Y-%m-%d")
        
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            for report_id, filename in reports:
                df_sheets = {}
                
                if report_id == '11001':
                    query = "EXEC dbo.[0101003_RoomTypeForecastAnalysis_OR] ?, ?, 1, '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', 0, 0, 0, 0, 0, -1, -1, -1, 0, 0"
                    cursor.execute(query, (start_date, end_date))
                    columns = [col[0] for col in cursor.description]
                    rows = cursor.fetchall()
                    df = pd.DataFrame.from_records([list(r) for r in rows], columns=columns)
                    df_sheets["Room Type Forecast"] = df
                elif report_id == '101001':
                    query = "EXEC dbo.[0101001_GeneralForecastAnalysis_OR] ?, ?, 1, '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', 0, 0, 0, 0, 0, -1, -1, -1, 0, ''"
                    cursor.execute(query, (start_date, end_date))
                    columns = [col[0] for col in cursor.description]
                    rows = cursor.fetchall()
                    df = pd.DataFrame.from_records([list(r) for r in rows], columns=columns)
                    df_sheets["General Forecast"] = df
                elif report_id == '445':
                    query = "EXEC dbo.[0201002_CancelReservationReport] '2015-01-01', '2030-12-31', ?, ?, '2015-01-01', '2030-12-31', '2015-01-01', '2030-12-31', 1, '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', 'Cancelled', '', '', '', '', '', 0, 0, '', 0, ''"
                    cursor.execute(query, (start_date, end_date))
                    columns = [col[0] for col in cursor.description]
                    rows = cursor.fetchall()
                    df = pd.DataFrame.from_records([list(r) for r in rows], columns=columns)
                    if not df.empty:
                        if 'AgencyCode' in df.columns:
                            df = df[~df['AgencyCode'].astype(str).str.upper().str.contains('COMP', na=False)]
                        exclude_names = ['AAA', 'TOLA', 'TEST', 'UNUSED', 'DUMMY', 'BLOK', 'ADIL']
                        for name in exclude_names:
                            if 'Lastname1' in df.columns:
                                df = df[~df['Lastname1'].astype(str).str.upper().str.contains(name, na=False)]
                            if 'Firstname1' in df.columns:
                                df = df[~df['Firstname1'].astype(str).str.upper().str.contains(name, na=False)]
                    df_sheets["Cancelled Reservations"] = df
                elif report_id == '0101005':
                    query = "EXEC dbo.[0101005_NationalityForecastAnalysis_OR] ?, ?, 1, '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', 0, 0, 0, 0, 0, -1, -1, -1, 0, ''"
                    cursor.execute(query, (start_date, end_date))
                    columns = [col[0] for col in cursor.description]
                    rows = cursor.fetchall()
                    df = pd.DataFrame.from_records([list(r) for r in rows], columns=columns)
                    df_sheets["Nationality Forecast"] = df
                elif report_id == '0101006':
                    query = "EXEC dbo.[0101006_BoardTypeForecastAnalysis_OR] ?, ?, 1, '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', 0, 0, 0, 0, 0, -1, -1, -1, 0"
                    cursor.execute(query, (start_date, end_date))
                    columns = [col[0] for col in cursor.description]
                    rows = cursor.fetchall()
                    df = pd.DataFrame.from_records([list(r) for r in rows], columns=columns)
                    df_sheets["Board Type Forecast"] = df
                elif report_id == '0103901_agency' or report_id == '0103901_board':
                    query = "EXEC dbo.[0103901_AccommodationAnalysis] 'This Period', '2015-01-01', '2030-12-31', '2015-01-01', '2030-12-31', '2015-01-01', '2030-12-31', '2015-01-01', '2030-12-31', ?, ?, 1, '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', '', 0, 0, '', '', 0, '', 0, 0, 0, '', 0, 0, '', '', '', ''"
                    cursor.execute(query, (start_date, end_date))
                    columns = [col[0] for col in cursor.description]
                    rows = cursor.fetchall()
                    df_raw = pd.DataFrame.from_records([list(r) for r in rows], columns=columns)
                    agency_col = next((c for c in df_raw.columns if 'AGENCY' in c.upper() or 'ACENTE' in c.upper()), None)
                    board_col = next((c for c in df_raw.columns if 'BOARD' in c.upper() or 'PANSIYON' in c.upper()), None)
                    pax_col = next((c for c in df_raw.columns if 'PAX' in c.upper() or 'KISI' in c.upper() or 'ADULT' in c.upper()), None)
                    room_col = next((c for c in df_raw.columns if 'ROOM' in c.upper() or 'ODA' in c.upper()), None)
                    price_col = next((c for c in df_raw.columns if 'PRICE' in c.upper() or 'REV' in c.upper() or 'TUTAR' in c.upper() or 'EUR' in c.upper() or 'TL' in c.upper()), None)
                    if not agency_col: agency_col = df_raw.columns[0]
                    if not board_col: board_col = df_raw.columns[min(1, len(df_raw.columns)-1)]
                    df_sheets["Raw Data"] = df_raw
                    if report_id == '0103901_agency':
                        agg_dict = {}
                        if room_col: agg_dict[room_col] = 'sum'
                        if pax_col: agg_dict[pax_col] = 'sum'
                        if price_col: agg_dict[price_col] = 'sum'
                        if agg_dict:
                            df_grouped = df_raw.groupby(agency_col).agg(agg_dict).reset_index()
                            totals = {agency_col: 'GENEL TOPLAM'}
                            for col, metric in agg_dict.items():
                                totals[col] = df_grouped[col].sum()
                            df_grouped = pd.concat([df_grouped, pd.DataFrame([totals])], ignore_index=True)
                            df_sheets["Acente Bazinda Analiz"] = df_grouped
                        else:
                            df_sheets["Acente Bazinda Analiz"] = df_raw
                    else:
                        agg_dict = {}
                        if room_col: agg_dict[room_col] = 'sum'
                        if pax_col: agg_dict[pax_col] = 'sum'
                        if price_col: agg_dict[price_col] = 'sum'
                        if agg_dict:
                            df_grouped = df_raw.groupby([agency_col, board_col]).agg(agg_dict).reset_index()
                            totals = {agency_col: 'GENEL TOPLAM', board_col: ''}
                            for col, metric in agg_dict.items():
                                totals[col] = df_grouped[col].sum()
                            df_grouped = pd.concat([df_grouped, pd.DataFrame([totals])], ignore_index=True)
                            df_sheets["Acente ve Pansiyon Analiz"] = df_grouped
                        else:
                            df_sheets["Acente ve Pansiyon Analiz"] = df_raw
                elif report_id == '03011007':
                    delta = end_date - start_date
                    all_dfs = []
                    days_to_run = min(delta.days + 1, 31)
                    for i in range(days_to_run):
                        current_run_date = start_date + datetime.timedelta(days=i)
                        query = "EXEC dbo.[0301007_DepartmentRevenueTaxDetailReport] 1, '', ?, 0, 0, 'EUR', ''"
                        cursor.execute(query, (current_run_date,))
                        columns = [col[0] for col in cursor.description]
                        rows = cursor.fetchall()
                        if rows:
                            day_df = pd.DataFrame.from_records([list(r) for r in rows], columns=columns)
                            day_df.insert(0, "Rapor Tarihi", current_run_date.strftime("%Y-%m-%d"))
                            all_dfs.append(day_df)
                    if all_dfs:
                        df = pd.concat(all_dfs, ignore_index=True)
                        df_sheets["Department Revenue Tax"] = df
                    else:
                        df_sheets["Department Revenue Tax"] = pd.DataFrame(columns=["Status", "Message"], data=[["Empty", "Secilen tarihlerde veri bulunamadi."]])
                
                # Generate Styled Excel workbook in-memory
                excel_out = io.BytesIO()
                with pd.ExcelWriter(excel_out, engine='openpyxl') as writer:
                    for s_name, df_data in df_sheets.items():
                        df_data.to_excel(writer, sheet_name=s_name, index=False)
                    workbook = writer.book
                    for s_name in df_sheets.keys():
                        worksheet = workbook[s_name]
                        style_excel_sheet(worksheet)
                excel_out.seek(0)
                
                # Add to ZIP
                zip_file.writestr(filename, excel_out.read())
                
        zip_buffer.seek(0)
        conn.close()
        
        # Download response
        date_stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M")
        download_name = f"Sedna_Tum_Raporlar_{date_stamp}.zip"
        
        return send_file(
            zip_buffer,
            mimetype="application/zip",
            as_attachment=True,
            download_name=download_name
        )
    except Exception as e:
        if conn: conn.close()
        return f"ZIP oluşturulurken hata meydana geldi: {str(e)}", 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5090, debug=False)
