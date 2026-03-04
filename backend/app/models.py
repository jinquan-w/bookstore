from . import db

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    password = db.Column(db.String(128), nullable=False)  # 密码使用 MD5 加密
    role = db.Column(db.String(10), nullable=False)        # 'admin' 或 'super'
    realname = db.Column(db.String(64))
    gender = db.Column(db.String(10))
    age = db.Column(db.Integer)

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "role": self.role,
            "realname": self.realname,
            "gender": self.gender,
            "age": self.age
        }
        
class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    isbn = db.Column(db.String(20), unique=True, nullable=False)
    title = db.Column(db.String(100), nullable=False)
    author = db.Column(db.String(50))
    publisher = db.Column(db.String(50))
    retail_price = db.Column(db.Float)
    stock = db.Column(db.Integer, default=0)
    is_deleted = db.Column(db.Boolean, default=False)

    def to_dict(self):
        return {
            'id': self.id,
            'isbn': self.isbn,
            'title': self.title,
            'author': self.author,
            'publisher': self.publisher,
            'retail_price': self.retail_price,
            'stock': self.stock,
            'is_deleted': self.is_deleted
        }

class Purchase(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float, nullable=False)  # 单本进货价格
    status = db.Column(db.String(20), default='pending')  # pending / paid / returned
    created_at = db.Column(db.DateTime, default=db.func.now())
    is_stocked = db.Column(db.Boolean, default=False)  # 是否已入库

    book = db.relationship('Book', backref=db.backref('purchases', lazy=True))

    def to_dict(self):
        return {
            'id': self.id,
            'book_id': self.book_id,
            'book_title': self.book.title,
            'retail_price': self.book.retail_price,
            'quantity': self.quantity,
            'price': self.price,
            'status': self.status,
            'created_at': self.created_at.isoformat(),
            'is_stocked': self.is_stocked
        }

class Sale(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('book.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.now())

    book = db.relationship('Book', backref=db.backref('sales', lazy=True))

    def to_dict(self):
        return {
            'id': self.id,
            'book_id': self.book_id,
            'book_title': self.book.title,
            'quantity': self.quantity,
            'total_price': self.total_price,
            'created_at': self.created_at.isoformat()
        }

class Bill(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    bill_type = db.Column(db.String(10))  # 'in' 收入，'out' 支出
    amount = db.Column(db.Float)
    description = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=db.func.now())

    def to_dict(self):
        return {
            'id': self.id,
            'bill_type': self.bill_type,
            'amount': self.amount,
            'description': self.description,
            'created_at': self.created_at.isoformat()
        }
