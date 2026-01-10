#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
农产品行情API调用脚本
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
    'url': 'https://api.shumaidata.com/v10/farm-price/product'
}

# 农产品类型映射
GENUS_TYPES = {
    '1': '畜产',
    '2': '水产', 
    '3': '粮油',
    '4': '果品',
    '5': '蔬菜'
}

def generate_signature(appid, timestamp, app_security):
    """
    生成API签名
    签名算法：appid&timestamp&app_security，然后MD5加密
    """
    sign_string = f"{appid}&{timestamp}&{app_security}"
    return hashlib.md5(sign_string.encode('utf-8')).hexdigest()

def fetch_farm_products(genus_code, name=None):
    """
    获取农产品产品列表
    
    Args:
        genus_code: 农产品种类代码 (1-畜产,2-水产,3-粮油,4-果品,5-蔬菜)
        name: 农产品名称 (可选，支持模糊查询)
    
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
        'genus_code': genus_code
    }
    
    # 如果指定了产品名称，添加到参数中
    if name:
        params['name'] = name
    
    try:
        print(f"正在获取 {GENUS_TYPES.get(genus_code, '未知类型')} 产品数据...")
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
            products = data.get('list', [])
            print(f"获取到 {len(products)} 个产品")
            return result
        else:
            print(f"API调用失败: {result}")
            return result
            
    except requests.exceptions.RequestException as e:
        print(f"网络请求错误: {e}")
        return {'success': False, 'msg': f'网络请求错误: {e}'}
    except Exception as e:
        print(f"未知错误: {e}")
        return {'success': False, 'msg': f'未知错误: {e}'}

def save_mock_data(data, genus_code, name=None):
    """
    保存API数据到本地mock文件
    
    Args:
        data: API响应数据
        genus_code: 农产品种类代码
        name: 产品名称（可选）
    """
    try:
        # 确定文件名
        genus_name = GENUS_TYPES.get(genus_code, '未知类型')
        if name:
            filename = f"mock_data/{name}_{genus_name}_products.json"
        else:
            filename = f"mock_data/{genus_name}_products.json"
        
        # 确保目录存在
        import os
        os.makedirs('mock_data', exist_ok=True)
        
        # 添加时间戳和调用信息
        enriched_data = {
            'fetch_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'genus_code': genus_code,
            'genus_name': genus_name,
            'query_name': name,
            'api_response': data
        }
        
        # 保存数据
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(enriched_data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 数据已保存到: {filename}")
        return filename
        
    except Exception as e:
        print(f"❌ 保存数据失败: {e}")
        return None

def main():
    """
    主函数：获取所有类型的农产品数据
    """
    print("🌾 农产品行情API调用开始...")
    print(f"AppID: {API_CONFIG['appid']}")
    print(f"API地址: {API_CONFIG['url']}")
    print("=" * 50)
    
    # 存储所有获取的数据
    all_data = {}
    
    # 获取每种农产品类型的数据
    for genus_code, genus_name in GENUS_TYPES.items():
        print(f"\n🔍 正在获取 {genus_name} 产品数据...")
        
        # 获取该类型的所有产品
        result = fetch_farm_products(genus_code)
        
        if result.get('success'):
            # 保存到本地mock文件
            save_mock_data(result, genus_code)
            
            # 存储到内存中
            all_data[genus_code] = {
                'genus_name': genus_name,
                'data': result
            }
            
            # 获取产品列表
            products = result.get('data', {}).get('list', [])
            print(f"📋 {genus_name} 产品列表:")
            for product in products[:5]:  # 只显示前5个
                print(f"   - {product.get('name', 'N/A')} ({product.get('code', 'N/A')})")
            if len(products) > 5:
                print(f"   ... 还有 {len(products) - 5} 个产品")
                
        else:
            print(f"❌ 获取 {genus_name} 数据失败")
            all_data[genus_code] = {
                'genus_name': genus_name,
                'data': result,
                'error': True
            }
        
        # 添加延迟，避免请求过于频繁
        time.sleep(1)
    
    # 保存汇总数据
    try:
        summary_data = {
            'fetch_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'total_types': len(GENUS_TYPES),
            'successful_calls': sum(1 for item in all_data.values() if not item.get('error', False)),
            'data': all_data
        }
        
        with open('mock_data/summary_all_products.json', 'w', encoding='utf-8') as f:
            json.dump(summary_data, f, ensure_ascii=False, indent=2)
        
        print(f"\n✅ 汇总数据已保存到: mock_data/summary_all_products.json")
        
    except Exception as e:
        print(f"❌ 保存汇总数据失败: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 农产品行情API调用完成！")
    print(f"📁 所有数据已保存到 mock_data/ 目录")

if __name__ == "__main__":
    main()