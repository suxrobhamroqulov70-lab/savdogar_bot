import pandas as pd
import os
from openpyxl.styles import Font, Fill, Alignment, PatternFill, Border, Side

def generate_installment_excel(orders, file_path):
    """
    Generates an Excel file from a list of installment orders with professional styling.
    """
    status_map = {
        'pending': 'Kutilmoqda',
        'confirmed': 'Tasdiqlangan',
        'rejected': 'Rad etilgan'
    }
    
    data = []
    for o in orders:
        status_val = o.get('status', '')
        uzbek_status = status_map.get(str(status_val).lower(), status_val)
        
        data.append({
            'ID': f"#{o['id']}",
            'Sana': str(o['created_at'])[:19],
            'Mijoz': o['user_name'],
            'Telefon': o['user_phone'],
            'Pasport': o['passport'],
            'Brend': o['brand'],
            'Model': o['model'],
            'Xotira': o['memory'],
            'IMEI': o['imei'],
            'Umumiy Narx': f"{o['total_price']:,.0f}",
            'Boshlang\'ich': f"{o['initial_payment']:,.0f}",
            'Muddat (oy)': o['months'],
            'Oylik To\'lov': f"{o['monthly_payment']:,.0f}",
            'Status': uzbek_status
        })
    
    df = pd.DataFrame(data)
    
    # Create a writer with openpyxl engine
    with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Muddatli To\'lovlar')
        
        workbook = writer.book
        worksheet = writer.sheets['Muddatli To\'lovlar']
        
        # Styles
        header_fill = PatternFill(start_color='4F81BD', end_color='4F81BD', fill_type='solid')
        header_font = Font(color='FFFFFF', bold=True)
        center_alignment = Alignment(horizontal='center', vertical='center')
        thin_border = Border(
            left=Side(style='thin'), 
            right=Side(style='thin'), 
            top=Side(style='thin'), 
            bottom=Side(style='thin')
        )
        
        # Alternating row colors
        alt_fill = PatternFill(start_color='EBF1DE', end_color='EBF1DE', fill_type='solid')

        # Apply styles to headers
        for col_num, value in enumerate(df.columns.values):
            cell = worksheet.cell(row=1, column=col_num + 1)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = center_alignment
            cell.border = thin_border

        # Apply styles to data and auto-adjust column width
        for i, col in enumerate(df.columns):
            max_len = max(
                df[col].astype(str).map(len).max(),
                len(str(col))
            ) + 2  # Give some extra space
            
            column_letter = chr(65 + i) if i < 26 else f"{chr(64 + i // 26)}{chr(65 + i % 26)}"
            worksheet.column_dimensions[column_letter].width = max_len
            
            for row in range(2, len(df) + 2):
                cell = worksheet.cell(row=row, column=i + 1)
                cell.border = thin_border
                
                # Align numbers to right, others to left/center
                if col in ['Umumiy Narx', 'Boshlang\'ich', 'Oylik To\'lov', 'Muddat (oy)']:
                    cell.alignment = Alignment(horizontal='right')
                else:
                    cell.alignment = Alignment(horizontal='center')
                
                # Alternating row color
                if row % 2 == 0:
                    cell.fill = alt_fill

                # Special color for Status
                if col == 'Status':
                    status_val = str(cell.value).lower()
                    if 'confirm' in status_val or 'tasdiq' in status_val:
                        cell.font = Font(color='008000', bold=True) # Green
                    elif 'pending' in status_val or 'kut' in status_val:
                        cell.font = Font(color='808000', bold=True) # Olive/Yellow
                    elif 'reject' in status_val or 'rad' in status_val:
                        cell.font = Font(color='FF0000', bold=True) # Red

    return file_path
