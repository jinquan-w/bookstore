from flask import Blueprint, request, jsonify
from app import db
from app.models import Book

bp = Blueprint('books', __name__, url_prefix='/books')

@bp.route('/add', methods=['POST'])
def add_book():
    data = request.json
    if not data.get('isbn') or not data.get('title'):
        return jsonify({'error': 'ISBN 和书名不能为空'}), 400

    # ISBN 唯一校验
    if Book.query.filter_by(isbn=data['isbn']).first():
        return jsonify({'error': 'ISBN 已存在'}), 409

    book = Book(
        isbn=data['isbn'],
        title=data['title'],
        author=data.get('author', ''),
        publisher=data.get('publisher', ''),
        retail_price=data.get('retail_price', 0.0),
        stock=data.get('stock', 0)
    )
    db.session.add(book)
    db.session.commit()
    return jsonify({'message': '图书添加成功'})

@bp.route('/list', methods=['GET'])
def list_books():
    books = Book.query.filter_by(is_deleted=False).all()
    return jsonify([b.to_dict() for b in books])

@bp.route('/update/<int:book_id>', methods=['PUT'])
def update_book(book_id):
    book = Book.query.get(book_id)
    if not book:
        return jsonify({'error': '书籍不存在'}), 404

    data = request.json
    book.title = data.get('title', book.title)
    book.author = data.get('author', book.author)
    book.publisher = data.get('publisher', book.publisher)
    book.retail_price = data.get('retail_price', book.retail_price)
    db.session.commit()
    return jsonify({'message': '图书信息已更新'})

@bp.route('/delete/<int:book_id>', methods=['DELETE'])
def delete_book(book_id):
    book = Book.query.get(book_id)
    if not book:
        return jsonify({'error': '书籍不存在'}), 404

    book.is_deleted = True
    db.session.commit()
    return jsonify({'message': '图书已标记为删除'})
