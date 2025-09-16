#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import requests
import json
import sqlite3
import time

def get_record_from_db(db_path):
    """从数据库获取跑步记录"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT * FROM record LIMIT 1")
        record = cursor.fetchone()
        
        if record:
            # 获取字段名
            cursor.execute("PRAGMA table_info(record)")
            columns = [column[1] for column in cursor.fetchall()]
            
            # 创建字典
            record_dict = dict(zip(columns, record))
            return record_dict
        else:
            print("数据库中没有记录")
            return None
            
    except Exception as e:
        print(f"读取数据库时出错: {e}")
        return None
    finally:
        conn.close()

def upload_running_record(record_data, token):
    """上传跑步记录到服务器"""
    
    # API端点
    url = "http://www.changdongli.top:8060/Cs/cs"
    
    # 请求头
    headers = {
        'token': token,
        'Content-Type': 'application/x-www-form-urlencoded',
        'User-Agent': 'RunningApp/1.0'
    }
    
    # 请求参数
    data = {
        'num': record_data['num'],
        'date': record_data['date'],
        'point': str(len(record_data['pathline'].split('|'))),  # 轨迹点数
        'distance': record_data['distance'],
        'duration': record_data['duration'],
        'step': record_data['step'],
        'locations': record_data['pathline'],
        'calorie': record_data['calorie'],
        'tmd': record_data['tmd']
    }
    
    print("=== 上传数据 ===")
    print(f"URL: {url}")
    print(f"Token: {token[:50]}...")
    print(f"数据: {json.dumps(data, indent=2, ensure_ascii=False)}")
    
    try:
        # 发送POST请求
        response = requests.post(url, headers=headers, data=data, timeout=10)
        
        print(f"\n=== 响应结果 ===")
        print(f"状态码: {response.status_code}")
        print(f"响应头: {dict(response.headers)}")
        print(f"响应内容: {response.text}")
        
        # 解析响应
        if response.status_code == 200:
            try:
                result = response.json()
                if result.get('res') == '1' or result.get('res') == 1:
                    print("✅ 上传成功！")
                    return True
                else:
                    print(f"❌ 上传失败: {result.get('msg', '未知错误')}")
                    return False
            except json.JSONDecodeError:
                print(f"❌ 响应不是有效的JSON: {response.text}")
                return False
        else:
            print(f"❌ HTTP错误: {response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ 请求失败: {e}")
        return False

def main():
    """主函数"""
    # 配置
    db_path = "record.db"
    token = ""
    
    print("=== 跑步记录API上传工具 ===")
    
    # 1. 从数据库读取记录
    print("1. 读取数据库记录...")
    record_data = get_record_from_db(db_path)
    
    if not record_data:
        print("❌ 无法读取数据库记录")
        return
    
    print(f"✅ 读取到记录: ID={record_data['id']}, 用户={record_data['num']}")
    
    # 2. 上传记录
    print("\n2. 上传记录到服务器...")
    success = upload_running_record(record_data, token)
    
    if success:
        print("\n🎉 上传完成！")
    else:
        print("\n💥 上传失败！")

if __name__ == "__main__":
    main()
