# 测试数据库连接与功能
import sys
import os
# 自动添加项目根路径（核心修复）
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.pgsql import db  # 直接绝对导入

# 测试1：查询数据
def test_query():
    try:
        with db:
            data = db.query_all("SELECT * FROM admin.account_number LIMIT 5;")
            print("查询成功！数据：")
            for item in data:
                print(item)
    except Exception as e:
        print("查询失败：", e)

# 测试2：插入单条数据
def test_insert():
    try:
        sql = """
        INSERT INTO admin.account_number (patient_id, name, patient_key, pain_data)
        VALUES (%s, %s, %s, %s);
        """
        with db:
            db.execute(sql, (["P1001"], ["测试患者"], ["KEY1001"], 4.2))
            print("插入数据成功！")
    except Exception as e:
        print("插入失败：", e)

if __name__ == '__main__':
    print("开始测试数据库...")
    test_query()
    # test_insert()  # 需要时打开