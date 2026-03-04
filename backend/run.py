from app import create_app
from app.models import db, User
import hashlib

def init_super_admin():
    # 检查是否已有超级管理员
    existing = User.query.filter_by(role='super').first()
    if not existing:
        # 插入默认超级管理员
        default_admin = User(
            username='superadmin',
            password=hashlib.md5('admin123'.encode()).hexdigest(),
            realname='超级管理员',
            gender='男',
            age=30,
            role='super'
        )
        db.session.add(default_admin)
        db.session.commit()
        print("已创建默认超级管理员账户（用户名: superadmin / 密码: admin123）")

if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        db.create_all()
        init_super_admin()  # 插入种子数据
    app.run(debug=True)
