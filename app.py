from flask import Flask, jsonify
from flask_cors import CORS
import gspread
from google.oauth2.service_account import Credentials
import json
import os

app = Flask(__name__)
CORS(app)

# ============================================================
# إعداد الاتصال بـ Google Sheets
# ============================================================
# مسار ملف credentials
CREDENTIALS_FILE = "google-credentials.json"

# نطاقات الوصول المطلوبة
SCOPES = ["https://www.googleapis.com/auth/spreadsheets.readonly"]

# معرف Google Sheet (الموجود في رابط الصفحة)
# مثال: https://docs.google.com/spreadsheets/d/SPREADSHEET_ID/edit
SPREADSHEET_ID = "اضغط هنا معرف الشيت الخاص بك"  # <-- استبدل هذا

def get_sheet_data(sheet_name):
    """قراءة بيانات من شيت معين في Google Sheets"""
    try:
        # تحميل بيانات الاعتماد من ملف JSON
        creds = Credentials.from_service_account_file(CREDENTIALS_FILE, scopes=SCOPES)
        client = gspread.authorize(creds)
        
        # فتح الشيت بالمعرف
        sheet = client.open_by_key(SPREADSHEET_ID)
        worksheet = sheet.worksheet(sheet_name)
        
        # قراءة جميع البيانات
        data = worksheet.get_all_records()
        return data
    except Exception as e:
        return {"error": str(e)}

# ============================================================
# 1. قراءة الأصناف
# ============================================================
def get_items():
    data = get_sheet_data("الأصناف")
    if isinstance(data, dict) and "error" in data:
        return data
    return data

# ============================================================
# 2. قراءة المخزون وحساب أيام التغطية
# ============================================================
def get_inventory():
    try:
        items = get_sheet_data("الأصناف")
        inv_data = get_sheet_data("المخزون")
        
        if isinstance(items, dict) and "error" in items:
            return items
        if isinstance(inv_data, dict) and "error" in inv_data:
            return inv_data
        
        # حساب إجمالي الكميات المنصرفة لكل صنف
        total_out = {}
        for row in inv_data:
            if row.get("Movement Type") == "Out":
                code = row.get("Item Code")
                qty = row.get("Quantity", 0)
                total_out[code] = total_out.get(code, 0) + qty
        
        days = 365
        inventory_list = []
        for item in items:
            code = item.get("Item Code")
            stock = item.get("Current Stock", 0)
            
            if code in total_out and total_out[code] > 0:
                avg_daily = total_out[code] / days
                days_coverage = stock / avg_daily if avg_daily > 0 else 999
            else:
                days_coverage = 999
            
            inventory_list.append({
                "code": code,
                "name": item.get("Item Name"),
                "stock": int(stock),
                "daysCoverage": round(float(days_coverage), 1)
            })
        
        return inventory_list
    except Exception as e:
        return {"error": str(e)}

# ============================================================
# 3. قراءة المعاملات المالية وحساب المؤشرات
# ============================================================
def get_financials():
    try:
        data = get_sheet_data("المعاملات المالية")
        if isinstance(data, dict) and "error" in data:
            return data
        
        total_revenue = 0
        total_expenses = 0
        
        for row in data:
            amount = row.get("Amount", 0)
            if row.get("Transaction Type") == "إيراد":
                total_revenue += amount
            elif row.get("Transaction Type") == "مصروف":
                total_expenses += amount
        
        return {
            "totalRevenue": float(total_revenue),
            "totalExpenses": float(total_expenses),
            "totalProfit": float(total_revenue - total_expenses)
        }
    except Exception as e:
        return {"error": str(e)}

# ============================================================
# 4. قراءة رصيد الخزنة
# ============================================================
def get_cash_balance():
    try:
        data = get_sheet_data("الخزنة والكاش")
        if isinstance(data, dict) and "error" in data:
            return 0
        
        if data and len(data) > 0:
            last_row = data[-1]
            return float(last_row.get("Balance After", 0))
        return 0
    except Exception as e:
        return 0

# ============================================================
# 5. API: جلب جميع البيانات
# ============================================================
@app.route('/api/dashboard', methods=['GET'])
def dashboard():
    try:
        inventory = get_inventory()
        financials = get_financials()
        cash = get_cash_balance()
        
        if isinstance(inventory, dict) and "error" in inventory:
            return jsonify({"error": inventory["error"]}), 500
        
        response_data = {
            "companyName": "DR SABRY KEBISH DASHBOARD PRO",
            "activity": "مستحضرات تجميل",
            "totalRevenue": financials.get("totalRevenue", 0),
            "totalProfit": financials.get("totalProfit", 0),
            "totalExpenses": financials.get("totalExpenses", 0),
            "cashBalance": cash,
            "inventory": inventory,
            "monthlyProfit": [80000, 60000, 40000, 20000, 55000, 70000],
            "expensesDistribution": [40, 30, 15, 15]
        }
        
        return jsonify(response_data)
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ============================================================
# تشغيل الخادم
# ============================================================
if __name__ == '__main__':
    app.run(debug=True, port=5000)