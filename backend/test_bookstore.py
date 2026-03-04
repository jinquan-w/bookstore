import requests

BASE_URL = "http://localhost:5000"

# 全局变量
headers = {}
super_user = {"username": "superadmin", "password": "admin123"}
normal_user = {"username": "admin1", "password": "admin123"}

def login(user):
    print(f"\n Logging in as {user['username']}")
    res = requests.post(f"{BASE_URL}/users/login", json=user)
    if res.status_code == 200:
        token = res.json()['user']
        headers['user'] = token
        print(" Login successful")
        return token
    else:
        print(" Login failed:", res.text)
        return None

def create_admin():
    print("\n Creating new admin (only superadmin allowed)")
    data = {
        "username": "admin1",
        "password": "admin123",
        "realname": "张三",
        "gender": "男",
        "age": 26,
        "role": headers['user']['role']
    }
    res = requests.post(f"{BASE_URL}/users/create_user", json=data)
    print(" Response:", res.json())

def update_profile():
    print("\n Updating personal info")
    data = {
        "username": headers['user']['username'],
        "role": headers['user']['role'],
        "update": {
            "realname": "张管理员",
            "gender": "男",
            "age": 27
        }
    }
    res = requests.put(f"{BASE_URL}/users/update_me", json=data)
    print(" Response:", res.json())

def add_book():
    print("\n Adding a new book")
    data = {
        "isbn": "9789999000011",
        "title": "Python入门教程",
        "author": "测试作者",
        "publisher": "测试出版社",
        "retail_price": 0,  # 零售价暂不设
        "stock": 0
    }
    res = requests.post(f"{BASE_URL}/books/add", json=data)
    print(" Response:", res.json())

def soft_delete_book(book_id):
    print(f"\n Soft deleting book id={book_id}")
    res = requests.delete(f"{BASE_URL}/books/delete/{book_id}")
    print(" Response:", res.json())

def list_books():
    print("\n Listing available books")
    res = requests.get(f"{BASE_URL}/books/list")
    books = res.json()
    for b in books:
        print(f" {b['id']} - {b['title']} (Stock: {b['stock']}, Price: {b['retail_price']})")
    return books

def purchase_new_book():
    print("\n Purchasing a new book (not in system)")
    data = {
        "is_new_book": True,
        "isbn": "9789999000012",
        "title": "Flask从入门到部署",
        "author": "张三",
        "publisher": "测试社",
        "quantity": 20,
        "price": 25
    }
    res = requests.post(f"{BASE_URL}/purchases/add", json=data)
    print(" Response:", res.json())

def list_purchases():
    print("\n Listing purchase records")
    res = requests.get(f"{BASE_URL}/purchases/list")
    purchases = res.json()
    for p in purchases:
        print(f" ID {p['id']} - {p['book_title']} - 状态:{p['status']} - 入库:{p['is_stocked']}")
    return purchases

def pay_purchase(purchase_id):
    print(f"\n Paying for purchase ID {purchase_id}")
    res = requests.post(f"{BASE_URL}/purchases/pay/{purchase_id}")
    print(" Response:", res.json())

def stockin(purchase_id, price=None):
    print(f"\n Stocking in purchase ID {purchase_id}")
    data = {}
    if price is not None:
        data['retail_price'] = price
    res = requests.post(f"{BASE_URL}/purchases/stockin/{purchase_id}", json=data)
    print(" Response:", res.json())

def simulate_sale(book_id, quantity):
    print(f"\n Selling book id={book_id} quantity={quantity}")
    data = {
        "book_id": book_id,
        "quantity": quantity
    }
    res = requests.post(f"{BASE_URL}/sales/buy", json=data)
    print(" Response:", res.json())

def list_bills():
    print("\n Listing bills")
    res = requests.get(f"{BASE_URL}/bills/list")
    for bill in res.json():
        print(f" {bill['created_at']} - {bill['bill_type']} - ¥{bill['amount']} - {bill['description']}")

def run_tests():
    # 1. 超级管理员登录并创建新管理员
    login(super_user)
    create_admin()

    # 2. 添加图书、软删除一本
    add_book()
    books = list_books()
    if books:
        soft_delete_book(books[0]['id'])

    # 3. 普通管理员登录
    login(normal_user)
    update_profile()

    # 4. 采购新图书，付款，入库（带零售价）
    purchase_new_book()
    purchases = list_purchases()
    for p in purchases:
        if p['status'] == 'pending':
            pay_purchase(p['id'])

    # 再次加载，找到 paid 但未入库的
    purchases = list_purchases()
    for p in purchases:
        if p['status'] == 'paid' and not p['is_stocked']:
            stockin(p['id'], price=49.9)

    # 5. 销售一本入库图书
    books = list_books()
    if books:
        simulate_sale(books[0]['id'], 2)

    # 6. 查看账单
    list_bills()

if __name__ == "__main__":
    run_tests()
