#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
分析农产品最新参考价数据
"""

import json
import os
from datetime import datetime

def analyze_newest_prices():
    """分析最新价格数据"""
    
    print("📊 农产品最新参考价数据分析报告")
    print("=" * 60)
    
    try:
        # 读取汇总数据
        with open('mock_data/prices/all_newest_prices_summary.json', 'r', encoding='utf-8') as f:
            summary_data = json.load(f)
        
        print(f"分析时间: {summary_data['last_updated']}")
        print(f"总产品数: {summary_data['total_products']}")
        
        # 统计有效数据
        valid_products = []
        invalid_products = []
        
        for product in summary_data['products']:
            product_name = product['product_name']
            regions = product.get('regions', [])
            
            if not regions:
                invalid_products.append(product)
                continue
                
            # 检查是否有有效价格数据
            has_valid_data = False
            for region in regions:
                api_response = region.get('api_response', {})
                data = api_response.get('data', {})
                ret_code = data.get('ret_code', '')
                
                if ret_code == '0' and data.get('list'):
                    has_valid_data = True
                    break
            
            if has_valid_data:
                valid_products.append(product)
            else:
                invalid_products.append(product)
        
        print(f"\n💰 有效价格数据: {len(valid_products)} 个产品")
        print(f"⚠️ 无效数据: {len(invalid_products)} 个产品")
        print(f"✅ 成功率: {len(valid_products)/len(summary_data['products'])*100:.1f}%")
        
        print("\n📈 有效价格数据详情:")
        print("-" * 60)
        
        all_prices = []
        for i, product in enumerate(valid_products, 1):
            product_name = product['product_name']
            regions = product.get('regions', [])
            
            print(f"{i:2d}. {product_name}")
            
            for region in regions:
                api_response = region.get('api_response', {})
                data = api_response.get('data', {})
                ret_code = data.get('ret_code', '')
                
                if ret_code == '0' and data.get('list'):
                    price_list = data.get('list', [])
                    province = region.get('province', '')
                    city = region.get('city', '')
                    
                    print(f"    📍 地区: {province}{city}")
                    print(f"    📋 数据条数: {len(price_list)} 条")
                    
                    for j, price_item in enumerate(price_list, 1):
                        date = price_item.get('date', '')
                        money = price_item.get('money', 0)
                        unit = price_item.get('unit', '')
                        address = price_item.get('address', '')
                        
                        print(f"      {j}. 💰 {money}{unit} | 📅 {date} | 📍 {address}")
                        
                        all_prices.append({
                            'product': product_name,
                            'province': province,
                            'city': city,
                            'date': date,
                            'money': money,
                            'unit': unit,
                            'address': address
                        })
                    
                    print()
        
        # 价格统计分析
        if all_prices:
            prices = [p['money'] for p in all_prices]
            print(f"📊 价格统计:")
            print(f"    最低价格: {min(prices):.2f} 元")
            print(f"    最高价格: {max(prices):.2f} 元") 
            print(f"    平均价格: {sum(prices)/len(prices):.2f} 元")
            print(f"    价格样本数: {len(prices)} 个")
        
        print("\n❌ 无效数据详情:")
        print("-" * 60)
        
        for i, product in enumerate(invalid_products, 1):
            product_name = product['product_name']
            regions = product.get('regions', [])
            
            print(f"{i:2d}. {product_name}")
            
            for region in regions:
                api_response = region.get('api_response', {})
                data = api_response.get('data', {})
                ret_code = data.get('ret_code', '')
                remark = data.get('remark', '')
                province = region.get('province', '')
                city = region.get('city', '')
                
                print(f"    📍 地区: {province}{city}")
                print(f"    📝 错误信息: {remark}")
                print()
        
        # 保存详细分析报告
        analysis_report = {
            'analysis_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'total_products': len(summary_data['products']),
            'valid_products_count': len(valid_products),
            'invalid_products_count': len(invalid_products),
            'success_rate': len(valid_products)/len(summary_data['products'])*100,
            'valid_products': valid_products,
            'invalid_products': invalid_products,
            'price_statistics': {
                'min_price': min([p['money'] for p in all_prices]) if all_prices else 0,
                'max_price': max([p['money'] for p in all_prices]) if all_prices else 0,
                'avg_price': sum([p['money'] for p in all_prices])/len(all_prices) if all_prices else 0,
                'total_price_samples': len(all_prices)
            },
            'all_price_data': all_prices
        }
        
        with open('mock_data/reports/newest_price_analysis_report.json', 'w', encoding='utf-8') as f:
            json.dump(analysis_report, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 详细分析报告已保存到: mock_data/reports/newest_price_analysis_report.json")
        
    except Exception as e:
        print(f"❌ 分析价格数据时出错: {e}")

def list_newest_price_files():
    """列出最新价格数据文件"""
    print("\n📁 最新价格数据文件列表:")
    print("-" * 40)
    
    # 列出按产品分类的文件
    product_dir = 'mock_data/prices/by_product'
    if os.path.exists(product_dir):
        print("🔍 按产品分类:")
        files = [f for f in os.listdir(product_dir) if f.endswith('_newest_price.json')]
        files.sort()
        for file in files:
            file_path = os.path.join(product_dir, file)
            file_size = os.path.getsize(file_path)
            print(f"  📄 {file} ({file_size} bytes)")
    
    # 列出按地区分类的文件
    region_dir = 'mock_data/prices/by_region'
    if os.path.exists(region_dir):
        print("\n🗺️ 按地区分类:")
        for region in os.listdir(region_dir):
            region_path = os.path.join(region_dir, region)
            if os.path.isdir(region_path):
                files = [f for f in os.listdir(region_path) if f.endswith('_newest_price.json')]
                if files:
                    print(f"  📂 {region}:")
                    for file in files:
                        file_path = os.path.join(region_path, file)
                        file_size = os.path.getsize(file_path)
                        print(f"    📄 {file} ({file_size} bytes)")

if __name__ == "__main__":
    analyze_newest_prices()
    list_newest_price_files()