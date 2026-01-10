#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
农产品最新参考价API调用器
从农产品行情API获取最新价格数据并按层次结构保存
"""

import requests
import hashlib
import json
import os
from datetime import datetime
import time

# API配置
API_CONFIG = {
    'url': 'https://api.shumaidata.com/v10/farm-price/newest',
    'appid': 'ZcXPLclcfDfEhOH8UkMtGUFytjJdmXez',
    'app_security': 'aWN8wQ8vAyPAUomEOmFNyIAr4V3PL6ey'
}

# 测试产品和地区数据
TEST_DATA = [
    # 产品代码, 产品名称, 省份, 城市(可选)
    ('5wan_dou', '豌豆', '江苏', '南京'),
    ('5xi_lan_hua', '西兰花', '山东', '济南'),
    ('5sheng_cai', '生菜', '江苏', '南京'),
    ('5bo_cai', '菠菜', '北京', '北京'),
    ('5qie_zi', '茄子', '山东', '潍坊'),
    ('5dou_jiao', '豆角', '河北', '邯郸'),
    ('5lian_ou', '莲藕', '湖北', '武汉'),
    ('5xiang_cai', '香菜', '安徽', '合肥'),
    ('2ping_guo', '苹果', '山东', '烟台'),
    ('2cheng_zi', '橙子', '江西', '赣州'),
]

def generate_signature(appid, timestamp, app_security):
    """生成API签名"""
    sign_string = f"{appid}&{timestamp}&{app_security}"
    sign = hashlib.md5(sign_string.encode('utf-8')).hexdigest()
    return sign

def get_region_code(province):
    """根据省份获取地区代码"""
    region_mapping = {
        '江苏': 'east_china',
        '山东': 'north_china', 
        '北京': 'north_china',
        '河北': 'north_china',
        '湖北': 'central_china',
        '安徽': 'east_china',
        '江西': 'east_china',
        '浙江': 'east_china',
        '广东': 'south_china',
        '河南': 'central_china',
        '四川': 'southwest_china',
        '陕西': 'northwest_china',
        '湖南': 'central_china',
        '福建': 'east_china',
        '山西': 'north_china',
        '辽宁': 'northeast_china',
        '吉林': 'northeast_china',
        '黑龙江': 'northeast_china'
    }
    return region_mapping.get(province, 'other')

def call_price_api(product_code, product_name, province, city=None):
    """调用农产品最新参考价API"""
    
    # 生成时间戳和签名
    timestamp = str(int(time.time() * 1000))  # 毫秒时间戳
    sign = generate_signature(API_CONFIG['appid'], timestamp, API_CONFIG['app_security'])
    
    # 构建请求参数
    params = {
        'appid': API_CONFIG['appid'],
        'timestamp': timestamp,
        'sign': sign,
        'code': product_code,
        'pro': province
    }
    
    if city:
        params['city'] = city
    
    print(f"🔍 正在查询 {product_name} 在 {province}{city if city else ''} 的最新价格...")
    print(f"请求参数: {params}")
    
    try:
        # 发送API请求
        response = requests.get(API_CONFIG['url'], params=params, timeout=10)
        response.raise_for_status()
        
        result = response.json()
        print(f"API响应状态: {result.get('success')}")
        print(f"响应消息: {result.get('msg')}")
        
        if result.get('success'):
            data = result.get('data', {})
            price_list = data.get('list', [])
            
            if price_list:
                print(f"💰 获取到 {len(price_list)} 条价格数据")
                for item in price_list:
                    date = item.get('date', '')
                    unit = item.get('unit', '')
                    address = item.get('address', '')
                    money = item.get('money', 0)
                    print(f"  📅 {date} | 💰 {money}{unit} | 📍 {address}")
            else:
                print("⚠️ 未获取到价格数据")
            
            # 保存完整数据
            return result
        else:
            print(f"❌ API调用失败: {result.get('msg')}")
            return result
            
    except Exception as e:
        print(f"❌ 调用API时出错: {e}")
        return None

def save_price_data(result, product_name, province, city=None):
    """保存价格数据到层次化目录结构"""
    
    if not result:
        return False
    
    # 确定地区代码
    region_code = get_region_code(province)
    
    # 构建文件路径
    base_dir = "mock_data"
    
    # 保存到按地区分类的目录
    region_dir = os.path.join(base_dir, "prices", "by_region", region_code)
    os.makedirs(region_dir, exist_ok=True)
    
    # 构建文件名
    region_name = province
    if city:
        region_name += city
    filename = f"{product_name}_{region_name}_newest_price.json"
    region_file_path = os.path.join(region_dir, filename)
    
    # 保存数据
    price_data = {
        "fetch_time": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        "product_name": product_name,
        "province": province,
        "city": city,
        "region_code": region_code,
        "api_response": result
    }
    
    with open(region_file_path, 'w', encoding='utf-8') as f:
        json.dump(price_data, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 地区数据已保存到: {region_file_path}")
    
    # 保存到按产品分类的目录
    product_dir = os.path.join(base_dir, "prices", "by_product")
    os.makedirs(product_dir, exist_ok=True)
    
    # 按产品分类的文件名
    product_filename = f"{product_name}_all_regions_newest_price.json"
    product_file_path = os.path.join(product_dir, product_filename)
    
    # 如果文件已存在，读取现有数据并更新
    if os.path.exists(product_file_path):
        with open(product_file_path, 'r', encoding='utf-8') as f:
            existing_data = json.load(f)
    else:
        existing_data = {
            "product_name": product_name,
            "last_updated": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "regions": []
        }
    
    # 更新数据
    existing_data["last_updated"] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    # 检查是否已存在该地区数据
    region_info = {
        "province": province,
        "city": city,
        "region_code": region_code,
        "fetch_time": price_data["fetch_time"],
        "api_response": result
    }
    
    # 移除已存在的相同地区数据
    existing_data["regions"] = [
        r for r in existing_data["regions"] 
        if not (r["province"] == province and r.get("city") == city)
    ]
    
    # 添加新数据
    existing_data["regions"].append(region_info)
    
    # 保存产品分类数据
    with open(product_file_path, 'w', encoding='utf-8') as f:
        json.dump(existing_data, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 产品数据已保存到: {product_file_path}")
    
    return True

def update_summary_data():
    """更新价格数据汇总"""
    
    print("\n📊 更新价格数据汇总...")
    
    # 读取所有价格数据
    all_prices = []
    prices_dir = "mock_data/prices"
    
    # 扫描按产品分类的目录
    product_dir = os.path.join(prices_dir, "by_product")
    if os.path.exists(product_dir):
        for filename in os.listdir(product_dir):
            if filename.endswith('_newest_price.json'):
                file_path = os.path.join(product_dir, filename)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        all_prices.append(data)
                except Exception as e:
                    print(f"⚠️ 读取文件 {filename} 时出错: {e}")
    
    # 生成汇总报告
    summary_data = {
        "last_updated": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        "total_products": len(all_prices),
        "products": all_prices
    }
    
    # 保存汇总数据
    summary_file = os.path.join(prices_dir, "all_newest_prices_summary.json")
    with open(summary_file, 'w', encoding='utf-8') as f:
        json.dump(summary_data, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 价格汇总数据已保存到: {summary_file}")

def main():
    """主函数"""
    
    print("🌾 农产品最新参考价API调用开始...")
    print("=" * 60)
    print(f"API地址: {API_CONFIG['url']}")
    print(f"AppID: {API_CONFIG['appid']}")
    print("=" * 60)
    
    successful_calls = 0
    total_calls = len(TEST_DATA)
    
    for i, (product_code, product_name, province, city) in enumerate(TEST_DATA, 1):
        print(f"\n[{i}/{total_calls}] 开始查询...")
        
        # 调用API
        result = call_price_api(product_code, product_name, province, city)
        
        if result:
            # 保存数据
            if save_price_data(result, product_name, province, city):
                successful_calls += 1
            
            # 添加延迟避免API限流
            if i < total_calls:
                print("⏱️ 等待2秒避免API限流...")
                time.sleep(2)
    
    print(f"\n🎉 农产品最新参考价API调用完成！")
    print(f"📊 查询结果: {successful_calls}/{total_calls} 成功")
    
    # 更新汇总数据
    update_summary_data()
    
    print(f"\n📁 所有价格数据已保存到 mock_data/prices/ 目录")
    print(f"   - 按地区分类: mock_data/prices/by_region/")
    print(f"   - 按产品分类: mock_data/prices/by_product/")

if __name__ == "__main__":
    main()