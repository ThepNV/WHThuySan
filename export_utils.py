# export_utils.py
import pandas as pd
import sqlite3
from datetime import datetime
import os

def export_to_excel():
    # Trên Render: không có quyền ghi file vĩnh viễn → ghi vào /tmp
    output_dir = '/tmp' if os.path.exists('/tmp') else '.'
    
    # Dùng SQLAlchemy để truy vấn (thay vì SQLite thuần)
    from app import db
    from models import InventoryLog, Warehouse
    from sqlalchemy import text

    query = text("""
        SELECT 
            l.customer AS "Khách hàng",
            l.product_type AS "Loại hàng",
            l.process AS "Quy trình",
            l.breeding_method AS "Cách nuôi",
            l.packaging AS "Đóng gói",
            l.size AS "Size",
            w.name AS "Kho",
            l.white_box_9 AS "Thùng Chính",
            l.blue_box_9 AS "Thùng New",
            l.black_box_9 AS "Thùng Black",
            l.shrink_wrap_box_9 AS "Tạm Màng Co",
            l.temp_box AS "Thùng Tạm",
            l.loose_packs AS "Block lẻ",
            l.date AS "Ngày",
            l.direction AS "Nhập/Xuất",
            l.note AS "Ghi chú"
        FROM inventory_logs l
        JOIN warehouses w ON l.warehouse_id = w.id
    """)

    result = db.session.execute(query)
    rows = result.fetchall()
    columns = result.keys()

    df = pd.DataFrame(rows, columns=columns)
    filename = f"{output_dir}/bao_cao_kho_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    df.to_excel(filename, index=False)
    return filename