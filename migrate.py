#!/usr/bin/env python3
"""
蔬菜种植管理系统数据库迁移脚本
用于备份和恢复数据库数据
"""

import sqlite3
import os
import shutil
from datetime import datetime
import json

def backup_database(source_db='vegetable_farm.db', backup_dir='./backups'):
    """备份数据库"""
    if not os.path.exists(source_db):
        print(f"错误：源数据库文件 {source_db} 不存在")
        return None
    
    # 创建备份目录
    os.makedirs(backup_dir, exist_ok=True)
    
    # 生成备份文件名
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_filename = f"vegetable_farm_backup_{timestamp}.db"
    backup_path = os.path.join(backup_dir, backup_filename)
    
    try:
        # 复制数据库文件
        shutil.copy2(source_db, backup_path)
        print(f"数据库备份成功：{backup_path}")
        
        # 同时创建JSON格式的备份（便于查看数据）
        json_backup_path = os.path.join(backup_dir, f"vegetable_farm_data_{timestamp}.json")
        create_json_backup(source_db, json_backup_path)
        
        return backup_path
    except Exception as e:
        print(f"数据库备份失败：{e}")
        return None

def create_json_backup(db_path, json_path):
    """创建JSON格式的数据备份"""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # 获取所有表名
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall() if not row[0].startswith('sqlite_')]
    
    backup_data = {}
    
    for table in tables:
        cursor.execute(f"SELECT * FROM {table}")
        rows = cursor.fetchall()
        backup_data[table] = [dict(row) for row in rows]
    
    conn.close()
    
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(backup_data, f, ensure_ascii=False, indent=2, default=str)
    
    print(f"JSON备份创建成功：{json_path}")

def restore_database(backup_path, target_db='vegetable_farm.db'):
    """从备份恢复数据库"""
    if not os.path.exists(backup_path):
        print(f"错误：备份文件 {backup_path} 不存在")
        return False
    
    try:
        # 备份当前数据库（如果存在）
        if os.path.exists(target_db):
            current_backup = f"{target_db}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            shutil.copy2(target_db, current_backup)
            print(f"当前数据库已备份到：{current_backup}")
        
        # 恢复数据库
        shutil.copy2(backup_path, target_db)
        print(f"数据库恢复成功：{target_db}")
        return True
        
    except Exception as e:
        print(f"数据库恢复失败：{e}")
        return False

def migrate_to_production():
    """迁移到生产环境的完整流程"""
    print("=== 蔬菜种植管理系统 - 生产环境迁移 ===")
    
    # 检查是否存在开发数据库
    dev_db = 'vegetable_farm.db'
    if not os.path.exists(dev_db):
        print("错误：未找到开发数据库文件 vegetable_farm.db")
        return False
    
    # 1. 备份开发环境数据
    print("\n1. 备份开发环境数据...")
    backup_path = backup_database(dev_db, './backups')
    if not backup_path:
        return False
    
    # 2. 验证数据完整性
    print("\n2. 验证数据完整性...")
    if not validate_database(dev_db):
        print("错误：数据验证失败")
        return False
    
    # 3. 创建生产环境配置
    print("\n3. 创建生产环境配置...")
    create_production_config()
    
    print("\n=== 迁移完成 ===")
    print("下一步：")
    print("1. 将项目代码推送到代码仓库")
    print("2. 在部署平台上配置环境变量")
    print("3. 部署应用")
    
    return True

def validate_database(db_path):
    """验证数据库完整性"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # 检查主要表是否存在
        required_tables = ['vegetables', 'plantings', 'harvest_records', 'daily_prices', 'pesticide_usage']
        for table in required_tables:
            cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table}'")
            if not cursor.fetchone():
                print(f"错误：缺少必需的表 {table}")
                return False
        
        # 检查数据量
        for table in required_tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"  {table}: {count} 条记录")
        
        print("数据验证通过")
        return True
        
    except Exception as e:
        print(f"数据验证失败：{e}")
        return False
    finally:
        conn.close()

def create_production_config():
    """创建生产环境配置文件"""
    config = {
        "FLASK_ENV": "production",
        "FLASK_DEBUG": "False",
        "SECRET_KEY": "your-secret-key-here",  # 生产环境需要更改
        "DATABASE_PATH": "/app/vegetable_farm.db"
    }
    
    with open('production_config.env', 'w') as f:
        for key, value in config.items():
            f.write(f"{key}={value}\n")
    
    print("生产环境配置文件创建完成：production_config.env")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("使用方法：")
        print("  python migrate.py backup    # 备份数据库")
        print("  python migrate.py restore <backup_file>  # 恢复数据库")
        print("  python migrate.py migrate   # 迁移到生产环境")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "backup":
        backup_database()
    elif command == "restore" and len(sys.argv) > 2:
        restore_database(sys.argv[2])
    elif command == "migrate":
        migrate_to_production()
    else:
        print("无效的命令")
        sys.exit(1)