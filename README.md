项目整体由三部分组成：
后端：python+flask，可使用postman进行测试
数据库：PostgreSQL，使用pgAdmin4
前端：Vue 3 + Element Plus + Axios
数据库中创建5个表，包含user，book，sale，bill，purchase
分别管理用户，书籍，售卖，账单，采购
项目总文件夹为bookstore-system，下分backend和frontend两个文件夹，分别管理后端和前端的文件


测试总共有两种方式，
1.	在backend文件夹中使用test_bookstore.py文件对后端和数据库进行测试。
在控制台进入backend文件夹后先启动venv虚拟空间(venv\Scripts\activate)，启动flask，随后使用python run.py 对数据库进行初始化(python run.py)（要求服务器在http://localhost:5000 已启动并且包含一个名为bookstore的数据库），随后可新开一个控制台进入backend文件夹运行test_bookstore.py文件，就能在控制台看见对数据库的操作，大部分功能在此文件夹中都已测试。

2.	通过前端进行测试。
那么不仅需要1中的服务器和虚拟系统及flask启动，并且要求进入frontend文件夹启动vue3系统，在控制台输入npm install 再输入npm run dev即可。
此时打开浏览器进入http://localhost:5173，可以看到登入界面，登入后即可对图书管理系统进行操作，这部分并没有任何自动的设定或者脚本，可以在1的部分测试完成后使用前端进行观察，或者继续进一步的测试以观察前端设计的完整性。
