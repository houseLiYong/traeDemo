#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
农产品行情地区均价查询API调用脚本
"""

import requests
import hashlib
import json
import time
from datetime import datetime

# API配置
API_CONFIG = {
    'appid': 'ZcXPLclcfDfEhOH8UkMtGUFytjJdmXez',
    'app_security': 'aWN8wQ8vAyPAUomEOmFNyIAr4V3PL6ey',
    'url': 'https://api.shumaidata.com/v10/farm-price/area'
}

# 测试产品和地区数据 - 使用更常见的蔬菜
TEST_DATA = [
    # 产品代码, 产品名称, 省份, 城市(可选)
    ('5wan_dou', '豌豆', '江苏', '南京'),  # 这个有数据
    ('5xi_lan_hua', '西兰花', '山东', '济南'),
    ('5sheng_cai', '生菜', '江苏', '南京'),
    ('5you_mai_cai', '油菜麦菜', '广东', '广州'),
    ('5bo_cai', '菠菜', '北京', '北京'),
    ('5qie_zi', '茄子', '山东', '潍坊'),
    ('5dou_jiao', '豆角', '河北', '邯郸'),
    ('5kong_xin_cai', '空心菜', '浙江', '杭州'),
    ('5lian_ou', '莲藕', '湖北', '武汉'),
    ('5xiang_cai', '香菜', '安徽', '合肥'),
]

def generate_signature(appid, timestamp, app_security):
    """
    生成API签名
    签名算法：appid&timestamp&app_security，然后MD5加密
    """
    sign_string = f"{appid}&{timestamp}&{app_security}"
    return hashlib.md5(sign_string.encode('utf-8')).hexdigest()

def fetch_area_price(code, product_name, province, city=None):
    """
    获取农产品地区均价
    
    Args:
        code: 农产品代码
        product_name: 产品名称（用于显示）
        province: 省份名称
        city: 城市名称（可选）
    
    Returns:
        dict: API响应数据
    """
    # 获取当前时间戳（毫秒）
    timestamp = str(int(time.time() * 1000))
    
    # 生成签名
    sign = generate_signature(API_CONFIG['appid'], timestamp, API_CONFIG['app_security'])
    
    # 构造请求参数
    params = {
        'appid': API_CONFIG['appid'],
        'timestamp': timestamp,
        'sign': sign,
        'code': code,
        'pro': province
    }
    
    # 如果指定了城市，添加到参数中
    if city:
        params['city'] = city
    
    try:
        print(f"🔍 正在查询 {product_name} 在 {province}{city if city else ''} 的价格...")
        print(f"请求参数: {params}")
        
        # 发送请求
        response = requests.get(API_CONFIG['url'], params=params, timeout=30)
        response.raise_for_status()
        
        # 解析响应
        result = response.json()
        print(f"API响应状态: {result.get('success')}")
        print(f"响应消息: {result.get('msg')}")
        
        if result.get('success'):
            data = result.get('data', {})
            price_info = {
                'unit': data.get('unit'),
                'avg_price': data.get('avg'),
                'sample_count': data.get('sample'),
                'order_no': data.get('orderNo')
            }
            
            # 检查是否有实际价格数据
            if data.get('ret_code') == '0' and data.get('avg'):
                print(f"📊 {product_name} 平均价格: {price_info['avg_price']}{price_info['unit']}")
                print(f"📋 样本数量: {price_info['sample_count']} 个")
                print(f"💰 订单号: {price_info['order_no']}")
            else:
                print(f"⚠️ {product_name} 在 {province}{city if city else ''} 没有找到价格数据")
                if data.get('remark'):
                    print(f"📝 备注信息: {data['remark']}")
            
            # 保存价格信息到结果中
            result['price_info'] = price_info
            return result
        else:
            print(f"❌ API调用失败: {result}")
            return result
            
    except requests.exceptions.RequestException as e:
        print(f"❌ 网络请求错误: {e}")
        return {'success': False, 'msg': f'网络请求错误: {e}'}
    except Exception as e:
        print(f"❌ 未知错误: {e}")
        return {'success': False, 'msg': f'未知错误: {e}'}

def save_price_data(data, code, product_name, province, city=None):
    """
    保存价格数据到本地mock文件
    
    Args:
        data: API响应数据
        code: 农产品代码
        product_name: 产品名称
        province: 省份
        city: 城市（可选）
    """
    try:
        # 确定文件名
        region = f"{province}{city if city else ''}"
        filename = f"mock_data/prices/{product_name}_{region}_price.json"
        
        # 确保目录存在
        import os
        os.makedirs('mock_data/prices', exist_ok=True)
        
        # 添加详细信息
        enriched_data = {
            'fetch_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'product_code': code,
            'product_name': product_name,
            'region': {
                'province': province,
                'city': city
            },
            'api_response': data
        }
        
        # 保存数据
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(enriched_data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 价格数据已保存到: {filename}")
        return filename
        
    except Exception as e:
        print(f"❌ 保存价格数据失败: {e}")
        return None

def save_all_prices_summary(all_data):
    """
    保存所有价格数据的汇总
    
    Args:
        all_data: 所有价格数据
    """
    try:
        summary_data = {
            'fetch_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'total_queries': len(all_data),
            'successful_queries': sum(1 for item in all_data if item.get('success', False)),
            'price_data': all_data
        }
        
        filename = 'mock_data/prices/all_area_prices_summary.json'
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(summary_data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 所有价格汇总数据已保存到: {filename}")
        return filename
        
    except Exception as e:
        print(f"❌ 保存汇总数据失败: {e}")
        return None

def main():
    """
    主函数：查询多个产品的地区均价
    """
    print("💰 农产品行情地区均价查询开始...")
    print(f"AppID: {API_CONFIG['appid']}")
    print(f"API地址: {API_CONFIG['url']}")
    print("=" * 60)
    
    # 存储所有获取的价格数据
    all_price_data = []
    
    # 查询每个产品的价格
    for code, product_name, province, city in TEST_DATA:
        print(f"\n{'='*50}")
        
        # 获取价格数据
        result = fetch_area_price(code, product_name, province, city)
        
        # 保存到本地mock文件
        if result.get('success'):
            save_price_data(result, code, product_name, province, city)
        else:
            # 即使失败也保存错误信息
            save_price_data(result, code, product_name, province, city)
        
        # 添加到汇总数据中
        price_entry = {
            'product_code': code,
            'product_name': product_name,
            'province': province,
            'city': city,
            'result': result
        }
        all_price_data.append(price_entry)
        
        # 添加延迟，避免请求过于频繁
        time.sleep(1)
    
    # 保存汇总数据
    save_all_prices_summary(all_price_data)
    
    print(f"\n{'='*60}")
    print("🎉 农产品行情地区均价查询完成！")
    
    # 统计结果
    successful = sum(1 for item in all_price_data if item['result'].get('success', False))
    total = len(all_price_data)
    print(f"📊 查询结果: {successful}/{total} 成功")
    
    print(f"📁 所有价格数据已保存到 mock_data/prices/ 目录")

if __name__ == "__main__":
    main()