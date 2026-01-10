#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
批量查询江苏省南京市农产品价格数据
基于mock_data/products中的所有产品分类
"""

import json
import requests
import time
import hashlib
from concurrent.futures import ThreadPoolExecutor, as_completed
import os

# API配置
API_URL = "https://api.shumaidata.com/v10/farm-price/area"
APP_ID = "ZcXPLclcfDfEhOH8UkMtGUFytjJdmXez"
APP_SECURITY = "aWN8wQ8vAyPAUomEOmFNyIAr4V3PL6ey"

# 查询参数
QUERY_PROVINCE = "江苏"
QUERY_CITY = "南京"

def generate_signature(app_id, timestamp, app_security):
    """生成API签名"""
    sign_str = f"{app_id}&{timestamp}&{app_security}"
    return hashlib.md5(sign_str.encode()).hexdigest()

def fetch_price_data(product_code, product_name, province, city=None):
    """调用农产品价格API获取数据"""
    timestamp = str(int(time.time() * 1000))
    
    # 生成签名
    sign = generate_signature(APP_ID, timestamp, APP_SECURITY)
    
    # 请求参数
    params = {
        'appid': APP_ID,
        'timestamp': timestamp,
        'sign': sign,
        'code': product_code,
        'pro': province
    }
    
    if city:
        params['city'] = city
        
    try:
        response = requests.get(API_URL, params=params, timeout=10)
        response.raise_for_status()
        result = response.json()
        
        # 处理API响应
        if result.get('success'):
            data = result.get('data', {})
            
            # 检查是否有实际价格数据
            if data.get('ret_code') == '0' and data.get('avg'):
                print(f"✅ {product_name} 平均价格: {data['avg']}{data.get('unit', '元')}")
                print(f"📊 样本数量: {data.get('sample', 'N/A')} 个")
            else:
                print(f"⚠️ {product_name} 在 {province}{city if city else ''} 没有找到价格数据")
                if data.get('remark'):
                    print(f"📝 备注信息: {data['remark']}")
            
            # 保存价格信息到结果中
            result['price_info'] = {
                'unit': data.get('unit'),
                'avg_price': data.get('avg'),
                'sample_count': data.get('sample'),
                'order_no': data.get('orderNo')
            }
            return {
                'product_code': product_code,
                'product_name': product_name,
                'province': province,
                'city': city,
                'result': result
            }
        else:
            print(f"❌ API调用失败: {result.get('msg')}")
            return {
                'product_code': product_code,
                'product_name': product_name,
                'province': province,
                'city': city,
                'result': result
            }
            
    except Exception as e:
        print(f"❌ 请求发生错误: {str(e)}")
        return {
            'product_code': product_code,
            'product_name': product_name,
            'province': province,
            'city': city,
            'result': {'error': str(e)}
        }

def load_all_products():
    """加载所有产品数据"""
    print("📊 加载所有产品数据...")
    
    all_products = []
    products_dir = "mock_data/products"
    
    categories = {
        "vegetables": "蔬菜",
        "fruits": "果品",
        "seafood": "水产", 
        "livestock": "畜产",
        "grain_oil": "粮油"
    }
    
    for category_dir, category_name in categories.items():
        file_path = f"{products_dir}/{category_dir}/products.json"
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                products = data.get('products', [])
                
                # 添加分类信息
                for product in products:
                    product['category'] = category_name
                    product['category_dir'] = category_dir
                    
                all_products.extend(products)
                print(f"✅ {category_name}: {len(products)} 个产品")
        else:
            print(f"❌ 未找到文件: {file_path}")
    
    print(f"📦 总产品数: {len(all_products)} 个")
    return all_products

def batch_query_prices(products, batch_size=20, max_workers=5):
    """批量查询价格数据"""
    print(f"\n🔄 开始批量查询价格数据...")
    print(f"📍 查询地区: {QUERY_PROVINCE} {QUERY_CITY}")
    print(f"⚡ 批次大小: {batch_size}, 最大并发: {max_workers}")
    
    results = []
    
    # 分批处理
    total_batches = (len(products) + batch_size - 1) // batch_size
    
    for i in range(0, len(products), batch_size):
        batch = products[i:i + batch_size]
        batch_num = i // batch_size + 1
        
        print(f"\n📦 处理批次 {batch_num}/{total_batches} ({len(batch)} 个产品)")
        
        # 使用线程池并发查询
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # 提交任务
            future_to_product = {
                executor.submit(
                    fetch_price_data, 
                    product['code'], 
                    product['name'],
                    QUERY_PROVINCE, 
                    QUERY_CITY
                ): product for product in batch
            }
            
            # 收集结果
            batch_results = []
            for future in as_completed(future_to_product):
                try:
                    result = future.result()
                    batch_results.append(result)
                    
                    # 添加短暂延迟避免频率限制
                    time.sleep(0.1)
                    
                except Exception as e:
                    product = future_to_product[future]
                    print(f"❌ 查询 {product['name']} 时发生错误: {str(e)}")
                    batch_results.append({
                        'product_code': product['code'],
                        'product_name': product['name'],
                        'province': QUERY_PROVINCE,
                        'city': QUERY_CITY,
                        'result': {'error': str(e)}
                    })
            
            results.extend(batch_results)
            
            # 批次间延迟
            if batch_num < total_batches:
                print(f"⏳ 批次间隔延迟 2秒...")
                time.sleep(2)
    
    print(f"\n🎉 批量查询完成! 总共查询 {len(results)} 个产品")
    return results

def save_results(results):
    """保存查询结果"""
    print("\n💾 保存查询结果...")
    
    # 保存详细结果
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    summary_file = f"mock_data/prices/{QUERY_PROVINCE}{QUERY_CITY}_价格查询汇总_{timestamp}.json"
    
    # 分类统计
    valid_prices = []
    invalid_prices = []
    
    for item in results:
        result = item.get('result', {})
        data = result.get('data', {})
        
        if data.get('ret_code') == '0' and data.get('avg'):
            valid_prices.append(item)
        else:
            invalid_prices.append(item)
    
    summary_data = {
        "query_info": {
            "province": QUERY_PROVINCE,
            "city": QUERY_CITY,
            "query_time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "total_products": len(results),
            "valid_prices": len(valid_prices),
            "invalid_prices": len(invalid_prices),
            "success_rate": len(valid_prices) / len(results) * 100 if results else 0
        },
        "price_data": results,
        "summary": {
            "有效价格数据": len(valid_prices),
            "无效/无数据": len(invalid_prices),
            "成功率": f"{len(valid_prices) / len(results) * 100:.1f}%" if results else "0%"
        }
    }
    
    with open(summary_file, 'w', encoding='utf-8') as f:
        json.dump(summary_data, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 详细结果已保存到: {summary_file}")
    
    # 保存分类结果到by_region目录
    region_dir = f"mock_data/prices/by_region/east_china"
    os.makedirs(region_dir, exist_ok=True)
    
    # 按分类保存
    category_results = {}
    for item in results:
        # 从产品代码推断分类
        code = item['product_code']
        category = "unknown"
        
        if code.startswith('1'):
            category = "畜产"
        elif code.startswith('2'):
            category = "水产"
        elif code.startswith('3'):
            category = "粮油"
        elif code.startswith('4'):
            category = "果品"
        elif code.startswith('5'):
            category = "蔬菜"
        
        if category not in category_results:
            category_results[category] = []
        
        category_results[category].append(item)
    
    for category, items in category_results.items():
        category_file = f"{region_dir}/{category}_{QUERY_PROVINCE}{QUERY_CITY}_价格数据.json"
        with open(category_file, 'w', encoding='utf-8') as f:
            json.dump({
                "category": category,
                "region": f"{QUERY_PROVINCE}{QUERY_CITY}",
                "query_time": time.strftime("%Y-%m-%d %H:%M:%S"),
                "total_products": len(items),
                "data": items
            }, f, ensure_ascii=False, indent=2)
        
        print(f"✅ {category}数据已保存到: {category_file}")

def print_summary(results):
    """打印查询摘要"""
    print("\n" + "="*60)
    print("📊 江苏省南京市农产品价格查询结果统计报告")
    print("="*60)
    
    # 分类统计
    category_stats = {}
    valid_count = 0
    
    for item in results:
        code = item['product_code']
        category = "未知分类"
        
        if code.startswith('1'):
            category = "畜产"
        elif code.startswith('2'):
            category = "水产"
        elif code.startswith('3'):
            category = "粮油"
        elif code.startswith('4'):
            category = "果品"
        elif code.startswith('5'):
            category = "蔬菜"
        
        if category not in category_stats:
            category_stats[category] = {'total': 0, 'valid': 0}
        
        category_stats[category]['total'] += 1
        
        result = item.get('result', {})
        data = result.get('data', {})
        
        if data.get('ret_code') == '0' and data.get('avg'):
            category_stats[category]['valid'] += 1
            valid_count += 1
    
    # 打印分类统计
    for category, stats in category_stats.items():
        success_rate = stats['valid'] / stats['total'] * 100 if stats['total'] > 0 else 0
        print(f"{category}: {stats['valid']}/{stats['total']} 个有效价格 ({success_rate:.1f}%)")
    
    print(f"\n总体统计:")
    print(f"🔢 总查询数: {len(results)} 个")
    print(f"✅ 有效价格: {valid_count} 个")
    print(f"❌ 无效数据: {len(results) - valid_count} 个")
    print(f"📈 成功率: {valid_count / len(results) * 100:.1f}%" if results else "0%")

def main():
    """主函数"""
    print("🌾 开始批量查询江苏省南京市农产品价格数据")
    print("="*60)
    
    # 加载产品数据
    all_products = load_all_products()
    
    if not all_products:
        print("❌ 没有找到产品数据，退出程序")
        return
    
    # 先查询前20个产品作为测试
    test_products = all_products[:20]
    print(f"\n🧪 先测试查询前 {len(test_products)} 个产品...")
    
    test_results = batch_query_prices(test_products, batch_size=5, max_workers=3)
    print_summary(test_results)
    
    # 询问是否继续全部查询
    print(f"\n❓ 是否继续查询全部 {len(all_products)} 个产品？(y/n): ", end="")
    response = input().strip().lower()
    
    if response in ['y', 'yes', '是', 'Y']:
        print(f"\n🚀 开始全部查询...")
        all_results = batch_query_prices(all_products, batch_size=20, max_workers=5)
        save_results(all_results)
        print_summary(all_results)
    else:
        print(f"\n✅ 退出程序。测试结果已保存。")

if __name__ == "__main__":
    main()