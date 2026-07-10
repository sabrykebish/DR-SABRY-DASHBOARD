import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, Alignment, PatternFill
import os

items_data = {
    "Item Code": ["ITEM-001", "ITEM-002", "ITEM-003", "ITEM-004", "ITEM-005",
                  "ITEM-006", "ITEM-007", "ITEM-008", "ITEM-009", "ITEM-010"],
    "Item Name": ["أحمر شفاه سائل", "كريم أساس", "مسكرة", "ظلال عيون", "كحل",
                  "شامبو", "بلسم", "كريم ترطيب", "زيت عطري", "ماسك وجه"],
    "Category": ["مكياج", "مكياج", "مكياج", "مكياج", "مكياج",
                 "عناية", "عناية", "عناية", "عطور", "عناية"],
    "Unit": ["قطعة", "قطعة", "قطعة", "قطعة", "قطعة",
             "قطعة", "قطعة", "قطعة", "قطعة", "قطعة"],
    "Purchase Price": [15, 25, 12, 20, 10, 18, 15, 30, 40, 22],
    "Selling Price": [30, 50, 25, 40, 20, 35, 30, 60, 80, 45],
    "Min Stock": [10, 8, 10, 5, 10, 6, 6, 5, 4, 5],
    "Current Stock": [25, 18, 30, 12, 22, 14, 10, 8, 6, 9]
}

inventory_data = {
    "Date": ["2026-01-15", "2026-02-10", "2026-03-05", "2026-04-20", 
             "2026-05-15", "2026-06-10", "2026-01-20", "2026-03-15"],
    "Item Code": ["ITEM-001", "ITEM-001", "ITEM-002", "ITEM-002",
                  "ITEM-003", "ITEM-003", "ITEM-004", "ITEM-005"],
    "Movement Type": ["In", "Out", "In", "Out", "In", "Out", "In", "In"],
    "Quantity": [30, 10, 20, 8, 40, 15, 12, 18],
    "Unit Price": [15, 30, 25, 50, 12, 25, 20, 10],
    "Total Amount": [450, 300, 500, 400, 480, 375, 240, 180],
    "Reference": ["فاتورة شراء 101", "فاتورة بيع 202", "فاتورة شراء 102", 
                  "فاتورة بيع 205", "فاتورة شراء 103", "فاتورة بيع 210",
                  "فاتورة شراء 104", "فاتورة شراء 105"],
    "Notes": ["-", "عميلة نادين", "-", "عميل أحمد", "-", "عميلة ليلى", "-", "-"]
}

financial_data = {
    "Date": ["2026-01-05", "2026-01-10", "2026-02-01", "2026-02-15",
             "2026-03-01", "2026-03-20", "2026-04-05", "2026-04-20"],
    "Transaction Type": ["إيراد", "مصروف", "إيراد", "مصروف", 
                         "إيراد", "مصروف", "إيراد", "مصروف"],
    "SubCategory": ["مبيعات", "مشتريات", "مبيعات", "رواتب",
                    "خدمات", "إيجار", "مبيعات", "مشتريات"],
    "Item Code": ["ITEM-001", "ITEM-002", "ITEM-003", "-",
                  "-", "-", "ITEM-001", "ITEM-006"],
    "Amount": [300, 500, 375, 6000, 2000, 3000, 450, 700],
    "Payment Method": ["كاش", "تحويل", "كاش", "تحويل", 
                       "كاش", "تحويل", "كاش", "تحويل"],
    "Description": ["فاتورة 101", "فاتورة شراء 55", "فاتورة 102", 
                    "رواتب يناير", "استشارة", "إيجار المكتب",
                    "فاتورة 103", "فاتورة شراء 56"],
    "Customer/Vendor": ["سارة", "مورد النور", "أحمد", "الموظفون",
                        "شركة الأمل", "شركة العقار", "نادين", "مورد السلام"]
}

cash_data = {
    "Date": ["2026-01-01", "2026-01-05", "2026-01-10", "2026-02-01",
             "2026-03-01", "2026-03-15", "2026-04-05"],
    "Type": ["قبض", "قبض", "صرف", "قبض", "قبض", "صرف", "قبض"],
    "Source": ["رصيد أول المدة", "مبيعات نقدية", "مشتريات نقدية", 
               "مبيعات نقدية", "خدمات نقدية", "مصروف نقدي", "مبيعات نقدية"],
    "Amount": [5000, 300, 200, 375, 2000, 150, 450],
    "Balance After": [5000, 5300, 5100, 5475, 7475, 7325, 7775],
    "Reference": ["-", "إيصال 1", "إيصال 2", "إيصال 3", 
                  "إيصال 4", "إيصال 5", "إيصال 6"],
    "Notes": ["بداية العام", "من سارة", "مورد", "من أحمد",
              "شركة الأمل", "مصروف طوارئ", "من نادين"]
}

def create_excel_file():
    filename = "DR_SABRY_KEBISH_Data.xlsx"
    
    df_items = pd.DataFrame(items_data)
    df_inventory = pd.DataFrame(inventory_data)
    df_financial = pd.DataFrame(financial_data)
    df_cash = pd.DataFrame(cash_data)
    
    with pd.ExcelWriter(filename, engine='openpyxl') as writer:
        df_items.to_excel(writer, sheet_name='الأصناف', index=False)
        df_inventory.to_excel(writer, sheet_name='المخزون', index=False)
        df_financial.to_excel(writer, sheet_name='المعاملات المالية', index=False)
        df_cash.to_excel(writer, sheet_name='الخزنة والكاش', index=False)
    
    wb = load_workbook(filename)
    
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        
        for cell in ws[1]:
            cell.font = Font(bold=True, color="FFFFFF", size=12)
            cell.fill = PatternFill(start_color="1A2B4C", end_color="1A2B4C", fill_type="solid")
            cell.alignment = Alignment(horizontal="center", vertical="center")
        
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 30)
            ws.column_dimensions[column_letter].width = adjusted_width
        
        for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
            for cell in row:
                if isinstance(cell.value, (int, float)):
                    cell.number_format = '#,##0.00'
                if cell.column_letter in ['A'] and cell.value:
                    cell.number_format = 'yyyy-mm-dd'
    
    wb.save(filename)
    print(f"✅ تم إنشاء ملف Excel بنجاح: {filename}")
    print("📂 الموقع:", os.path.abspath(filename))
    print("\n📋 الشيتات التي تم إنشاؤها:")
    print("  - الأصناف (10 أصناف)")
    print("  - المخزون (8 حركات)")
    print("  - المعاملات المالية (8 معاملات)")
    print("  - الخزنة والكاش (7 حركات)")

if __name__ == "__main__":
    create_excel_file()