"""演示文件：包含各种常见错误，用来测试 ai-review 的审查能力。"""

import os
import pickle

# --- 问题 1：硬编码密钥（安全 - HIGH）---
API_KEY = "sk-abc123def456ghi789jkl"


# --- 问题 2：空列表直接索引（Bug - HIGH）---
def get_first_item(items):
    return items[0]


# --- 问题 3：除零未检查（Bug - MEDIUM）---
def calculate_ratio(a, b):
    return a / b


# --- 问题 4：裸 except（风格 - HIGH）---
def load_data(filepath):
    try:
        with open(filepath) as f:
            return f.read()
    except:
        pass


# --- 问题 5：不安全的反序列化（安全 - CRITICAL）---
def load_user_data(data):
    return pickle.loads(data)


# --- 问题 6：SQL 注入（安全 - CRITICAL）---
def get_user(username):
    query = f"SELECT * FROM users WHERE name = '{username}'"
    return query  # 实际会执行这个查询


# --- 问题 7：循环里字符串拼接（性能 - MEDIUM）---
def build_report(items):
    result = ""
    for item in items:
        result += str(item) + ","
    return result


# --- 问题 8：N+1 查询（性能 - HIGH）---
def get_users_with_orders(user_ids):
    users = []
    for uid in user_ids:
        user = {"id": uid, "name": f"User{uid}"}  # 模拟数据库查询
        users.append(user)
    return users


# --- 问题 9：变量名没有意义（风格 - MEDIUM）---
def f(x, y, z):
    return x + y * z


# --- 问题 10：注释掉的代码（风格 - LOW）---
# def old_function():
#     data = fetch_data()
#     result = transform(data)
#     return save(result)


# --- 问题 11：文件未关闭（Bug - MEDIUM）---
def read_config(path):
    f = open(path)
    data = f.read()
    return data  # f 没有关闭！


# --- 问题 12：用 list 做成员检查（性能 - MEDIUM）---
def is_allowed(name):
    blocked = ["admin", "root", "superuser"]  # 应该用 set
    return name in blocked


# --- 问题 13：密码明文比较（安全 - HIGH）---
def check_password(input_pwd):
    stored_pwd = "admin123"  # 明文存储
    return input_pwd == stored_pwd


# --- 问题 14：循环内重复导入（风格 - LOW）---
def process_data(items):
    results = []
    for item in items:
        import json
        results.append(json.dumps(item))
    return results
