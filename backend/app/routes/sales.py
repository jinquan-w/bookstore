from flask import Blueprint, request, jsonify
from app import db
from app.models import Sale, Book, Bill

bp = Blueprint('sales', __name__, url_prefix='/sales')

@bp.route('/list', methods=['GET'])
def list_sales():
    sales = Sale.query.order_by(Sale.created_at.desc()).all()
    return jsonify([s.to_dict() for s in sales])

@bp.route('/buy', methods=['POST'])
def buy_book():
    data = request.json
    book_id = data.get('book_id')
    quantity = data.get('quantity')

    if not book_id or not quantity:
        return jsonify({'error': '缺少字段'}), 400

    book = Book.query.get(book_id)
    if not book:
        return jsonify({'error': '书籍不存在'}), 404

    if book.stock < quantity:
        return jsonify({'error': '库存不足'}), 400

    total_price = round(book.retail_price * quantity, 2)

    # 扣库存
    book.stock -= quantity

    # 创建销售记录
    sale = Sale(
        book_id=book_id,
        quantity=quantity,
        total_price=total_price
    )
    db.session.add(sale)

    # 创建账单记录
    bill = Bill(
        bill_type='in',
        amount=total_price,
        description=f'销售图书：{book.title} × {quantity}'
    )
    db.session.add(bill)

    db.session.commit()
    return jsonify({'message': '购买成功', 'total_price': total_price})
