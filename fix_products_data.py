#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
重新生成正确的产品数据文件
"""

import json

def regenerate_correct_products():
    """重新生成正确的产品文件"""
    
    print("🔄 重新生成正确的产品数据文件...")
    
    # 读取完整数据
    summary_file = "mock_data/products/summary_all_products.json"
    with open(summary_file, 'r', encoding='utf-8') as f:
        summary_data = json.load(f)
    
    # 正确的分类映射（根据实际API数据）
    category_mapping = {
        "1": {"name": "畜产", "dir": "livestock"},      # 畜产 - 243个产品
        "2": {"name": "水产", "dir": "seafood"},      # 水产 - 181个产品  
        "3": {"name": "粮油", "dir": "grain_oil"},     # 粮油 - 289个产品
        "4": {"name": "果品", "dir": "fruits"},        # 果品 - 276个产品
        "5": {"name": "蔬菜", "dir": "vegetables"}     # 蔬菜 - 502个产品
    }
    
    print("📊 正确的分类映射:")
    for code, info in category_mapping.items():
        data_list = summary_data['data'][code]['data']['data']['list']
        print(f"  {code}. {info['name']} -> {info['dir']}/ ({len(data_list)} 个产品)")
    
    print("\n🔄 重新生成产品文件:")
    
    for category_code, info in summary_data['data'].items():
        category_info = category_mapping.get(category_code)
        if not category_info:
            print(f"❌ 未找到分类 {category_code} 的映射")
            continue
            
        category_name = category_info['name']
        dir_name = category_info['dir']
        data_list = info['data']['data']['list']
        
        # 生成标准化的products.json
        products_data = {
            "category": category_name,
            "category_code": category_code,
            "description": f"{category_name}类农产品",
            "total_products": len(data_list),
            "last_updated": summary_data['fetch_time'],
            "data_source": "农产品行情API",
            "products": data_list
        }
        
        # 保存到对应目录
        output_file = f"mock_data/products/{dir_name}/products.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(products_data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ {category_name} ({len(data_list)} 个产品) -> {dir_name}/products.json")
        
        # 验证前几个产品
        sample_products = [p['name'] for p in data_list[:3]]
        print(f"   📝 样本: {', '.join(sample_products)}")
    
    print("\n🎉 所有产品文件重新生成完成！")

if __name__ == "__main__":
    regenerate_correct_products()