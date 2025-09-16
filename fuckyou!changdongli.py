#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sqlite3
import random
import hashlib
from datetime import datetime, time, timedelta

def init_database(db_path):
    """初始化数据库表结构"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # 创建record表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS record(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stratpoint TEXT,
                endpoint TEXT,
                pathline TEXT,
                distance TEXT,
                duration TEXT,
                averagespeed TEXT,
                date TEXT,
                num TEXT,
                step TEXT,
                calorie TEXT,
                flag TEXT,
                tmd TEXT
            )
        ''')
        
        # 创建parameter表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS parameter(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                value TEXT
            )
        ''')
        
        conn.commit()
        print("数据库表结构初始化完成")
        
    except Exception as e:
        print(f"初始化数据库时出错: {e}")
        conn.rollback()
    finally:
        conn.close()

def store_user_parameters(db_path):
    """存储用户登录后的参数到parameter表"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # 用户登录后的参数数据
        user_data = {
            'num': '',
            'token': '',
            'weight': '',
            'bd': '',
            'name': '',
            'flag': 'True',
            'headimgurl': 'http://www.changdongli.top:8090/static/img/grtx.jpg'
        }
        
        # 存储每个参数
        for param_name, param_value in user_data.items():
            cursor.execute("""
                INSERT OR REPLACE INTO parameter (name, value) 
                VALUES (?, ?)
            """, (param_name, param_value))
        
        conn.commit()
        print("用户参数存储成功")
        
    except Exception as e:
        print(f"存储参数时出错: {e}")
        conn.rollback()
    finally:
        conn.close()

def get_parameter(db_path, param_name):
    """获取指定参数的值"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT value FROM parameter WHERE name = ?", (param_name,))
        result = cursor.fetchone()
        return result[0] if result else None
        
    except Exception as e:
        print(f"获取参数时出错: {e}")
        return None
    finally:
        conn.close()

def random_time_within_range(start_time_str, end_time_str):
    """生成指定时间范围内的随机时间"""
    start_time = datetime.strptime(start_time_str, "%H:%M:%S").time()
    end_time = datetime.strptime(end_time_str, "%H:%M:%S").time()
    
    start_seconds = start_time.hour * 3600 + start_time.minute * 60 + start_time.second
    end_seconds = end_time.hour * 3600 + end_time.minute * 60 + end_time.second
    
    random_seconds = random.randint(0, end_seconds - start_seconds)
    random_time_seconds = start_seconds + random_seconds
    
    hours = random_time_seconds // 3600
    minutes = (random_time_seconds % 3600) // 60
    seconds = random_time_seconds % 60
    
    return time(hours, minutes, seconds).strftime("%H:%M:%S")

def generate_md5(distance, duration, date, num):
    """生成MD5校验值，模拟app中的算法"""
    data = f"{distance}{duration}{date}{num}wy"
    return hashlib.md5(data.encode('utf-8')).hexdigest()

def insert_new_record(db_path, input_date):
    """插入新的记录到数据库"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # 获取用户编号
        user_num = get_parameter(db_path, 'num')
        if not user_num:
            print("错误：未找到用户编号，请先存储用户参数")
            return
        
        # 查询最后一条记录
        cursor.execute("SELECT id, stratpoint, endpoint, pathline, num, flag, tmd FROM record ORDER BY id DESC LIMIT 1;")
        last_record = cursor.fetchone()
        
        # 设置新记录的 ID 和默认值
        if last_record:
            new_id = last_record[0] + 1
            new_stratpoint = last_record[1] if last_record[1] else "30.172167, 120.151207"
            new_endpoint = last_record[2] if last_record[2] else "30.171010, 120.152507"
            new_pathline = last_record[3] if last_record[3] else "30.172167, 120.151207|30.171800, 120.151500|30.171400, 120.151800|30.171010, 120.152507"
            new_flag = last_record[5] if last_record[5] is not None else 0
        else:
            new_id = 1
            new_stratpoint = "30.172167, 120.151207"
            new_endpoint = "30.171010, 120.152507"
            new_pathline = "30.172167, 120.151207|30.171800, 120.151500|30.171400, 120.151800|30.171010, 120.152507"
            new_flag = 0
        
        # 随机生成记录的其他字段值
        distance = round(5001 + random.random() * (5023 - 5001), 4)
        duration = random.randint(1350, 1489)
        average_speed = round(3002 + random.random() * (3356 - 3002), 1)
        step = random.randint(3145, 3325)
        calorie = random.randint(274, 302)
        
        # 生成随机时间并组合成完整的日期时间字符串
        random_time = random_time_within_range("14:00:00", "14:10:00")
        input_datetime = f"{input_date} {random_time}"
        
        # 生成MD5校验值
        new_tmd = generate_md5(str(int(distance)), str(duration), input_datetime, user_num)
        
        # 插入新记录到数据库
        cursor.execute("""
            INSERT INTO record (id, stratpoint, endpoint, pathline, distance, duration, averagespeed, date, num, step, calorie, flag, tmd)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        """, (new_id, new_stratpoint, new_endpoint, new_pathline, distance, duration, average_speed, input_datetime, user_num, step, calorie, new_flag, new_tmd))
        
        conn.commit()
        print(f"新记录插入成功，ID: {new_id}, 用户编号: {user_num}")
        
    except Exception as e:
        print(f"插入记录时出错: {e}")
        conn.rollback()
    finally:
        conn.close()

def main():
    """主函数"""
    # 设置随机数种子
    random.seed()
    
    # 数据库路径和输入日期
    db_path = "record.db"
    input_date = "2025-09-16"
    
    # 1. 初始化数据库
    init_database(db_path)
    
    # 2. 存储用户参数（包括token）
    store_user_parameters(db_path)
    
    # 3. 插入跑步记录
    insert_new_record(db_path, input_date)
    
    # 4. 验证token存储
    token = get_parameter(db_path, 'token')
    print(f"存储的token: {token[:50]}..." if token else "未找到token")

if __name__ == "__main__":
    main()