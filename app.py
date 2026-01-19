# app.py
import os
from flask import Flask, render_template, request, redirect, url_for, flash, session, send_file
from datetime import datetime, date
from models import db, User, Warehouse, InventoryLog

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'kho_quan_ly_2026')

# === CẤU HÌNH DATABASE ===
DATABASE_URL = os.environ.get('DATABASE_URL')
if DATABASE_URL:
    # Render cung cấp DATABASE_URL bắt đầu bằng 'postgres://'
    # Nhưng SQLAlchemy yêu cầu 'postgresql://'
    if DATABASE_URL.startswith("postgres://"):
        DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)
    app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL
else:
    # Chạy local: dùng SQLite
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///warehouse.db'

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# === KHỞI TẠO DỮ LIỆU ===
_initialized = False

@app.before_request
def initialize_database():
    global _initialized
    if not _initialized:
        with app.app_context():
            db.create_all()
            if not User.query.filter_by(username='admin').first():
                admin = User(username='admin', password='admin123', role='manager')
                ktt = Warehouse(name='Kho KTT')
                yk = Warehouse(name='Kho YK')
                db.session.add(admin)
                db.session.add(ktt)
                db.session.add(yk)
                db.session.commit()
        _initialized = True

# === DECORATOR PHÂN QUYỀN ===
def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# === ROUTES ===
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(
            username=request.form['username'],
            password=request.form['password']
        ).first()
        if user:
            session['user_id'] = user.id
            session['role'] = user.role
            session['username'] = user.username
            return redirect(url_for('dashboard'))
        flash('Sai tài khoản hoặc mật khẩu!')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/')
@login_required
def dashboard():
    now = datetime.now()
    hour = now.hour
    greeting = "Chào buổi sáng!" if 5 <= hour < 12 else "Chào buổi chiều!" if 12 <= hour < 18 else "Chào buổi tối!"
    date_str = now.strftime("%d/%m/%Y")

    customers = db.session.query(InventoryLog.customer).filter(
        InventoryLog.customer != 'CHUYEN_KHO'
    ).distinct().order_by(InventoryLog.customer).all()
    customers = [c[0] for c in customers]

    return render_template('dashboard.html',
        greeting=greeting,
        date_str=date_str,
        customers=customers,
        role=session['role']
    )

@app.route('/input', methods=['GET', 'POST'])
@login_required
def input_form():
    if request.method == 'POST':
        try:
            ktt = Warehouse.query.filter_by(name='Kho KTT').first()
            log = InventoryLog(
                customer=request.form['customer'],
                product_type=request.form['product_type'],
                process=request.form.get('process'),
                breeding_method=request.form.get('breeding_method'),
                packaging=request.form.get('packaging'),
                size=request.form.get('size'),
                white_box_9=int(request.form.get('white_box_9', 0)),
                blue_box_9=int(request.form.get('blue_box_9', 0)),
                black_box_9=int(request.form.get('black_box_9', 0)),
                shrink_wrap_box_9=int(request.form.get('shrink_wrap_box_9', 0)),
                temp_box=int(request.form.get('temp_box', 0)),
                loose_packs=int(request.form.get('loose_packs', 0)),
                date=datetime.strptime(request.form['date'], '%Y-%m-%d').date(),
                direction='nhap',
                warehouse_id=ktt.id,
                user_id=session['user_id']
            )
            db.session.add(log)
            db.session.commit()
            flash('Đã lưu nhập hàng!')
            return redirect(url_for('dashboard'))
        except Exception as e:
            flash(f'Lỗi: {str(e)}')
    return render_template('input_form.html', now=datetime.now())

@app.route('/output', methods=['GET', 'POST'])
@login_required
def output_form():
    customers = db.session.query(InventoryLog.customer).filter(
        InventoryLog.customer != 'CHUYEN_KHO'
    ).distinct().order_by(InventoryLog.customer).all()
    products = db.session.query(InventoryLog.product_type).distinct().order_by(InventoryLog.product_type).all()
    processes = db.session.query(InventoryLog.process).distinct().order_by(InventoryLog.process).all()
    sizes = db.session.query(InventoryLog.size).distinct().order_by(InventoryLog.size).all()

    if request.method == 'POST':
        try:
            ktt = Warehouse.query.filter_by(name='Kho KTT').first()
            log = InventoryLog(
                customer=request.form['customer'],
                product_type=request.form['product_type'],
                process=request.form.get('process'),
                breeding_method=request.form.get('breeding_method'),
                packaging=request.form.get('packaging'),
                size=request.form.get('size'),
                white_box_9=int(request.form.get('white_box_9', 0)),
                blue_box_9=int(request.form.get('blue_box_9', 0)),
                black_box_9=int(request.form.get('black_box_9', 0)),
                shrink_wrap_box_9=int(request.form.get('shrink_wrap_box_9', 0)),
                temp_box=int(request.form.get('temp_box', 0)),
                loose_packs=int(request.form.get('loose_packs', 0)),
                date=datetime.strptime(request.form['date'], '%Y-%m-%d').date(),
                direction='xuat',
                warehouse_id=ktt.id,
                user_id=session['user_id']
            )
            db.session.add(log)
            db.session.commit()
            flash('Đã lưu xuất hàng!')
            return redirect(url_for('dashboard'))
        except Exception as e:
            flash(f'Lỗi: {str(e)}')
    
    return render_template('output_form.html',
        customers=[c[0] for c in customers],
        products=[p[0] for p in products],
        processes=[p[0] for p in processes],
        sizes=[s[0] for s in sizes],
        now=datetime.now()
    )

@app.route('/transfer', methods=['GET', 'POST'])
@login_required
def transfer_form():
    warehouses = Warehouse.query.order_by(Warehouse.name).all()
    if request.method == 'POST':
        try:
            from_warehouse = Warehouse.query.filter_by(name='Kho KTT').first()
            to_warehouse_name = request.form['to_warehouse']
            to_warehouse = Warehouse.query.filter_by(name=to_warehouse_name).first()
            if not to_warehouse:
                to_warehouse = Warehouse(name=to_warehouse_name)
                db.session.add(to_warehouse)
                db.session.commit()

            data = {
                'customer': request.form.get('customer', 'CHUYEN_KHO'),
                'product_type': request.form['product_type'],
                'process': request.form.get('process'),
                'breeding_method': request.form.get('breeding_method'),
                'packaging': request.form.get('packaging'),
                'size': request.form.get('size'),
            }

            quantities = {
                'white_box_9': int(request.form.get('white_box_9', 0)),
                'blue_box_9': int(request.form.get('blue_box_9', 0)),
                'black_box_9': int(request.form.get('black_box_9', 0)),
                'shrink_wrap_box_9': int(request.form.get('shrink_wrap_box_9', 0)),
                'temp_box': int(request.form.get('temp_box', 0)),
            }

            total = sum(quantities.values())
            if total <= 0:
                flash('Vui lòng nhập số lượng để chuyển!')
                return redirect(url_for('transfer_form'))

            # Xuất từ kho nguồn → direction='xuat'
            out_log = InventoryLog(
                customer='CHUYEN_KHO',
                product_type=data['product_type'],
                process=data.get('process'),
                breeding_method=data.get('breeding_method'),
                packaging=data.get('packaging'),
                size=data.get('size'),
                white_box_9=quantities['white_box_9'],
                blue_box_9=quantities['blue_box_9'],
                black_box_9=quantities['black_box_9'],
                shrink_wrap_box_9=quantities['shrink_wrap_box_9'],
                temp_box=quantities['temp_box'],
                date=date.today(),
                direction='xuat',
                warehouse_id=from_warehouse.id,
                user_id=session['user_id'],
                note=f"Chuyển sang kho {to_warehouse_name}"
            )

            # Nhập vào kho đích → direction='nhap'
            in_log = InventoryLog(
                customer='CHUYEN_KHO',
                product_type=data['product_type'],
                process=data.get('process'),
                breeding_method=data.get('breeding_method'),
                packaging=data.get('packaging'),
                size=data.get('size'),
                white_box_9=quantities['white_box_9'],
                blue_box_9=quantities['blue_box_9'],
                black_box_9=quantities['black_box_9'],
                shrink_wrap_box_9=quantities['shrink_wrap_box_9'],
                temp_box=quantities['temp_box'],
                date=date.today(),
                direction='nhap',
                warehouse_id=to_warehouse.id,
                user_id=session['user_id'],
                note=f"Nhận từ kho Kho KTT"
            )

            db.session.add(out_log)
            db.session.add(in_log)
            db.session.commit()
            flash('Đã chuyển kho!')
            return redirect(url_for('dashboard'))
        except Exception as e:
            flash(f'Lỗi: {str(e)}')
    
    return render_template('transfer_form.html', warehouses=warehouses)

# ========== XEM TỒN KHO – ĐÃ SỬA LỖI XUẤT/NHẬP ==========
@app.route('/stock')
@login_required
def stock():
    customer = request.args.get('customer')
    product = request.args.get('product')
    process = request.args.get('process')
    size = request.args.get('size')
    warehouse = request.args.get('warehouse')

    # TÍNH TỒN ĐÚNG: NHẬP (+) - XUẤT (-)
    query = db.session.query(
        InventoryLog.customer,
        InventoryLog.product_type,
        InventoryLog.process,
        InventoryLog.size,
        Warehouse.name.label('warehouse_name'),
        db.func.sum(
            db.case((InventoryLog.direction == 'nhap', InventoryLog.white_box_9),
                    (InventoryLog.direction == 'xuat', -InventoryLog.white_box_9),
                    else_=0)
        ),
        db.func.sum(
            db.case((InventoryLog.direction == 'nhap', InventoryLog.blue_box_9),
                    (InventoryLog.direction == 'xuat', -InventoryLog.blue_box_9),
                    else_=0)
        ),
        db.func.sum(
            db.case((InventoryLog.direction == 'nhap', InventoryLog.black_box_9),
                    (InventoryLog.direction == 'xuat', -InventoryLog.black_box_9),
                    else_=0)
        ),
        db.func.sum(
            db.case((InventoryLog.direction == 'nhap', InventoryLog.shrink_wrap_box_9),
                    (InventoryLog.direction == 'xuat', -InventoryLog.shrink_wrap_box_9),
                    else_=0)
        ),
        db.func.sum(
            db.case((InventoryLog.direction == 'nhap', InventoryLog.temp_box),
                    (InventoryLog.direction == 'xuat', -InventoryLog.temp_box),
                    else_=0)
        ),
        db.func.sum(
            db.case((InventoryLog.direction == 'nhap', InventoryLog.loose_packs),
                    (InventoryLog.direction == 'xuat', -InventoryLog.loose_packs),
                    else_=0)
        )
    ).join(Warehouse).group_by(
        InventoryLog.customer,
        InventoryLog.product_type,
        InventoryLog.process,
        InventoryLog.size,
        Warehouse.name
    ).having(
        db.func.abs(
            db.func.sum(
                db.case((InventoryLog.direction == 'nhap', InventoryLog.white_box_9),
                        (InventoryLog.direction == 'xuat', -InventoryLog.white_box_9),
                        else_=0)
            ) +
            db.func.sum(
                db.case((InventoryLog.direction == 'nhap', InventoryLog.blue_box_9),
                        (InventoryLog.direction == 'xuat', -InventoryLog.blue_box_9),
                        else_=0)
            ) +
            db.func.sum(
                db.case((InventoryLog.direction == 'nhap', InventoryLog.black_box_9),
                        (InventoryLog.direction == 'xuat', -InventoryLog.black_box_9),
                        else_=0)
            ) +
            db.func.sum(
                db.case((InventoryLog.direction == 'nhap', InventoryLog.shrink_wrap_box_9),
                        (InventoryLog.direction == 'xuat', -InventoryLog.shrink_wrap_box_9),
                        else_=0)
            ) +
            db.func.sum(
                db.case((InventoryLog.direction == 'nhap', InventoryLog.temp_box),
                        (InventoryLog.direction == 'xuat', -InventoryLog.temp_box),
                        else_=0)
            ) +
            db.func.sum(
                db.case((InventoryLog.direction == 'nhap', InventoryLog.loose_packs),
                        (InventoryLog.direction == 'xuat', -InventoryLog.loose_packs),
                        else_=0)
            )
        ) > 0
    ).order_by(
        InventoryLog.customer,
        InventoryLog.product_type,
        InventoryLog.process,
        InventoryLog.size,
        Warehouse.name
    )

    # Áp dụng bộ lọc
    if customer and customer != '(Tất cả)':
        query = query.filter(InventoryLog.customer == customer)
    if product and product != '(Tất cả)':
        query = query.filter(InventoryLog.product_type == product)
    if process and process != '(Tất cả)':
        query = query.filter(InventoryLog.process == process)
    if size and size != '(Tất cả)':
        query = query.filter(InventoryLog.size == size)
    if warehouse and warehouse != '(Tất cả)':
        if warehouse == 'Kho KTT':
            query = query.filter(Warehouse.name == 'Kho KTT')
        elif warehouse == 'Kho YK':
            query = query.filter(Warehouse.name == 'Kho YK')
        else:
            query = query.filter(Warehouse.name == warehouse)

    results = query.all()

    # Lấy danh sách cho bộ lọc
    customers = db.session.query(InventoryLog.customer).filter(
        InventoryLog.customer != 'CHUYEN_KHO'
    ).distinct().order_by(InventoryLog.customer).all()
    products = db.session.query(InventoryLog.product_type).distinct().order_by(InventoryLog.product_type).all()
    processes = db.session.query(InventoryLog.process).distinct().order_by(InventoryLog.process).all()
    sizes = db.session.query(InventoryLog.size).distinct().order_by(InventoryLog.size).all()
    warehouses = Warehouse.query.order_by(Warehouse.name).all()

    return render_template('stock.html',
        results=results,
        customers=[c[0] for c in customers],
        products=[p[0] for p in products],
        processes=[p[0] for p in processes],
        sizes=[s[0] for s in sizes],
        warehouses=warehouses,
        filters={
            'customer': customer or '(Tất cả)',
            'product': product or '(Tất cả)',
            'process': process or '(Tất cả)',
            'size': size or '(Tất cả)',
            'warehouse': warehouse or '(Tất cả)'
        }
    )

@app.route('/manage_warehouses', methods=['GET', 'POST'])
@login_required
def manage_warehouses():
    if session['role'] != 'manager':
        flash('Chỉ quản lý mới được truy cập!')
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            name = request.form['name'].strip()
            if name and not Warehouse.query.filter_by(name=name).first():
                w = Warehouse(name=name)
                db.session.add(w)
                db.session.commit()
                flash('Đã thêm kho mới!')
        elif action == 'edit':
            w_id = request.form['id']
            new_name = request.form['name'].strip()
            if new_name:
                w = Warehouse.query.get(w_id)
                if w and w.name not in ['Kho KTT', 'Kho YK']:
                    w.name = new_name
                    db.session.commit()
                    flash('Đã cập nhật tên kho!')
        elif action == 'delete':
            w_id = request.form['id']
            w = Warehouse.query.get(w_id)
            if w and w.name not in ['Kho KTT', 'Kho YK']:
                count = InventoryLog.query.filter_by(warehouse_id=w_id).count()
                if count == 0:
                    db.session.delete(w)
                    db.session.commit()
                    flash('Đã xóa kho!')
                else:
                    flash('Kho đang có dữ liệu, không thể xóa!')

    warehouses = Warehouse.query.order_by(Warehouse.name).all()
    return render_template('manage_warehouses.html', warehouses=warehouses)

@app.route('/export')
@login_required
def export():
    try:
        from export_utils import export_to_excel
        filename = export_to_excel()
        return send_file(filename, as_attachment=True)
    except Exception as e:
        flash(f'Xuất thất bại: {str(e)}')
        return redirect(url_for('dashboard'))

@app.route('/old_data')
@login_required
def old_data():
    if session['role'] != 'manager':
        flash('Chỉ quản lý mới được truy cập!')
        return redirect(url_for('dashboard'))

    limit_date = date(date.today().year - 2, date.today().month, date.today().day)
    logs = InventoryLog.query.filter(InventoryLog.date < limit_date).order_by(InventoryLog.date).all()
    return render_template('old_data.html', logs=logs, limit_date=limit_date)

@app.route('/delete_old_data', methods=['POST'])
@login_required
def delete_old_data():
    if session['role'] != 'manager':
        return {'error': 'Không có quyền'}, 403
    limit_date = date(date.today().year - 2, date.today().month, date.today().day)
    deleted = InventoryLog.query.filter(InventoryLog.date < limit_date).delete()
    db.session.commit()
    return {'success': True, 'deleted': deleted}

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)