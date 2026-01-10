#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
农产品价格数据统计报告生成器
"""

import json
import os
from datetime import datetime

def analyze_price_data():
    """分析价格数据并生成报告"""
    
    try:
        # 读取价格汇总数据
        with open('mock_data/prices/all_area_prices_summary.json', 'r', encoding='utf-8') as f:
            summary_data = json.load(f)
        
        print("📊 农产品行情地区均价查询结果统计报告")
        print("=" * 60)
        print(f"查询时间: {summary_data['fetch_time']}")
        print(f"总查询数量: {summary_data['total_queries']}")
        
        # 统计有效价格数据
        valid_prices = []
        invalid_prices = []
        
        for item in summary_data['price_data']:
            result = item['result']
            data = result.get('data', {})
            
            if data.get('ret_code') == '0' and data.get('avg'):
                valid_prices.append(item)
            else:
                invalid_prices.append(item)
        
        print(f"有效价格数据: {len(valid_prices)} 个")
        print(f"无效/无数据: {len(invalid_prices)} 个")
        print(f"成功率: {len(valid_prices)/len(summary_data['price_data'])*100:.1f}%")
        
        print("\n💰 有效价格数据详情:")
        print("-" * 60)
        
        total_value = 0
        for i, item in enumerate(valid_prices, 1):
            result = item['result']
            data = result.get('data', {})
            price_info = result.get('price_info', {})
            
            product_name = item['product_name']
            province = item['province']
            city = item['city']
            avg_price = float(data.get('avg', 0))
            unit = data.get('unit', '斤')
            sample_count = data.get('sample', '0')
            order_no = data.get('orderNo', '')
            
            print(f"{i:2d}. {product_name} - {province}{city}")
            print(f"    💰 平均价格: {avg_price:.2f} {unit}")
            print(f"    📋 样本数量: {sample_count} 个")
            print(f"    🆔 订单号: {order_no}")
            print()
            
            total_value += avg_price
        
        if valid_prices:
            avg_price_all = total_value / len(valid_prices)
            print(f"📈 价格统计:")
            print(f"    最低价格: {min(float(item['result']['data']['avg']) for item in valid_prices):.2f} 元")
            print(f"    最高价格: {max(float(item['result']['data']['avg']) for item in valid_prices):.2f} 元")
            print(f"    平均价格: {avg_price_all:.2f} 元")
        
        print("\n⚠️ 无效数据详情:")
        print("-" * 60)
        
        for i, item in enumerate(invalid_prices, 1):
            result = item['result']
            data = result.get('data', {})
            
            product_name = item['product_name']
            province = item['province']
            city = item['city']
            remark = data.get('remark', '未知错误')
            
            print(f"{i:2d}. {product_name} - {province}{city}")
            print(f"    📝 错误信息: {remark}")
            print()
        
        # 保存分析报告
        report_data = {
            'analysis_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'total_queries': summary_data['total_queries'],
            'valid_prices_count': len(valid_prices),
            'invalid_prices_count': len(invalid_prices),
            'success_rate': len(valid_prices)/len(summary_data['price_data'])*100,
            'valid_prices': valid_prices,
            'invalid_prices': invalid_prices,
            'price_statistics': {
                'min_price': min(float(item['result']['data']['avg']) for item in valid_prices) if valid_prices else 0,
                'max_price': max(float(item['result']['data']['avg']) for item in valid_prices) if valid_prices else 0,
                'avg_price': total_value / len(valid_prices) if valid_prices else 0,
                'total_value': total_value
            }
        }
        
        with open('mock_data/prices/price_analysis_report.json', 'w', encoding='utf-8') as f:
            json.dump(report_data, f, ensure_ascii=False, indent=2)
        
        print("✅ 价格分析报告已保存到: mock_data/prices/price_analysis_report.json")
        
    except Exception as e:
        print(f"❌ 分析价格数据时出错: {e}")

def list_price_files():
    """列出所有价格数据文件"""
    print("\n📁 本地价格数据文件列表:")
    print("-" * 40)
    
    prices_dir = 'mock_data/prices'
    if os.path.exists(prices_dir):
        files = os.listdir(prices_dir)
        files.sort()
        
        for file in files:
            file_path = os.path.join(prices_dir, file)
            file_size = os.path.getsize(file_path)
            print(f"📄 {file} ({file_size} bytes)")
    else:
        print("❌ 价格数据目录不存在")

if __name__ == "__main__":
    analyze_price_data()
    list_price_files()