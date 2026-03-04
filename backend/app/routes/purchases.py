from flask import Blueprint, request, jsonify
from app import db
from app.models import Purchase, Book, Bill

bp = Blueprint('purchases', __name__, url_prefix='/purchases')

@bp.route('/add', methods=['POST'])
def add_purchase():
    data = request.json

    # 字段提取
    is_new_book = data.get('is_new_book', False)
    quantity = data.get('quantity')
    price = data.get('price')

    # 安全校验
    if not quantity or not price:
        return jsonify({'error': '缺少数量或单价'}), 400

    if is_new_book:
        # 采购新图书
        isbn = data.get('isbn')
        title = data.get('title')
        author = data.get('author')
        publisher = data.get('publisher')

        if not isbn or not title:
            return jsonify({'error': 'ISBN 和书名是必填项'}), 400

        # 查找是否已存在此图书
        book = Book.query.filter_by(isbn=isbn).first()

        if not book:
            book = Book(
                isbn=isbn,
                title=title,
                author=author,
                publisher=publisher,
                retail_price=0,  # 新书默认零售价为 0
                stock=0  # 新书默认库存为 0
            )
            db.session.add(book)
            db.session.flush()  # 保证 book.id 可用
        book_id = book.id

    else:
        # 采购已有图书
        book_id = data.get('book_id')
        if not book_id:
            return jsonify({'error': '未指定图书 ID'}), 400

    # 创建进货记录
    purchase = Purchase(
        book_id=book_id,
        quantity=quantity,
        price=price,
        status='pending',
        is_stocked=False
    )
    db.session.add(purchase)
    db.session.commit()

    return jsonify({'message': '进货记录创建成功'})

@bp.route('/list', methods=['GET'])
def list_purchases():
    purchases = Purchase.query.order_by(Purchase.created_at.desc()).all()
    return jsonify([p.to_dict() for p in purchases])

@bp.route('/pay/<int:purchase_id>', methods=['POST'])
def pay_purchase(purchase_id):
    purchase = Purchase.query.get(purchase_id)
    if not purchase:
        return jsonify({'error': '进货记录不存在'}), 404
    if purchase.status != 'pending':
        return jsonify({'error': '该记录已付款或已退货'}), 400

    purchase.status = 'paid'

    total_price = round(purchase.price * purchase.quantity, 2)
    book = db.relationship('Book', backref=db.backref('purchases', lazy=True))
    # 创建账单记录
    bill = Bill(
        bill_type='out',
        amount=total_price,
        description=f'销售图书：{purchase.book.title} × {purchase.quantity}'
    )
    db.session.add(bill)

    db.session.commit()
    return jsonify({'message': '付款成功'})

@bp.route('/return/<int:purchase_id>', methods=['POST'])
def return_purchase(purchase_id):
    purchase = Purchase.query.get(purchase_id)
    if not purchase:
        return jsonify({'error': '进货记录不存在'}), 404
    if purchase.status != 'pending':
        return jsonify({'error': '只能退未付款的进货'}), 400

    purchase.status = 'returned'
    db.session.commit()
    return jsonify({'message': '退货成功'})

@bp.route('/stockin/<int:purchase_id>', methods=['POST'])
def stock_in(purchase_id):
    data = request.json or {}
    retail_price = data.get('retail_price')

    purchase = Purchase.query.get(purchase_id)
    if not purchase:
        return jsonify({'error': '进货记录不存在'}), 404

    if purchase.status != 'paid':
        return jsonify({'error': '未付款，不能入库'}), 400

    if purchase.is_stocked:
        return jsonify({'error': '该记录已入库'}), 400

    book = Book.query.get(purchase.book_id)
    if not book:
        return jsonify({'error': '图书不存在'}), 404

    # 设置零售价格（如果需要）
    if book.retail_price is None or book.retail_price == 0:
        if not retail_price:
            return jsonify({'error': '请输入零售价格'}), 400
        book.retail_price = retail_price

    # 更新库存和入库状态
    book.stock += purchase.quantity
    purchase.is_stocked = True

    db.session.commit()
    return jsonify({'message': '入库成功'})

