from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS

db = SQLAlchemy()

def create_app():
    app = Flask(__name__)
    app.config.from_pyfile('../config.py')  # 读取配置

    db.init_app(app)     # 初始化数据库
    CORS(app)            # 允许跨域访问

    # 导入并注册蓝图（路由模块）
    from .routes import users, books, purchases, sales, bills

    app.register_blueprint(users.bp)
    app.register_blueprint(books.bp)
    app.register_blueprint(purchases.bp)
    app.register_blueprint(sales.bp)
    app.register_blueprint(bills.bp)

    return app

