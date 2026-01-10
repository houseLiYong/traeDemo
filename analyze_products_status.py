#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
分析products数据完整性并生成状态报告
"""

import json
import os
from datetime import datetime

def analyze_products_data():
    """分析产品数据完整性"""
    
    print("📋 Products数据完整性分析报告")
    print("=" * 60)
    
    # 读取完整的产品汇总数据
    summary_file = "mock_data/products/summary_all_products.json"
    with open(summary_file, 'r', encoding='utf-8') as f:
        summary_data = json.load(f)
    
    print(f"📊 完整数据来源: {summary_file}")
    print(f"📅 数据获取时间: {summary_data['fetch_time']}")
    print(f"🔢 总产品类别: {summary_data['total_types']}")
    print(f"✅ 成功获取: {summary_data['successful_calls']}/{summary_data['total_types']}")
    
    # 分析各类别数据
    category_mapping = {
        "1": {"name": "畜产", "dir": "livestock"},
        "2": {"name": "果品", "dir": "fruits"}, 
        "3": {"name": "水产", "dir": "seafood"},
        "4": {"name": "粮油", "dir": "grain_oil"},
        "5": {"name": "蔬菜", "dir": "vegetables"}
    }
    
    print(f"\n📈 各类别产品统计:")
    print("-" * 60)
    
    total_products = 0
    analysis_results = {}
    
    for category_code, info in summary_data['data'].items():
        category_name = info['genus_name']
        data_list = info['data']['data']['list']
        product_count = len(data_list)
        total_products += product_count
        
        category_info = category_mapping.get(category_code, {})
        dir_name = category_info.get('dir', 'unknown')
        
        print(f"{category_code}. {category_name}")
        print(f"   📦 产品数量: {product_count} 个")
        print(f"   📁 目录: products/{dir_name}/")
        
        # 检查现有文件
        existing_file = f"mock_data/products/{dir_name}/products.json"
        existing_count = 0
        if os.path.exists(existing_file):
            try:
                with open(existing_file, 'r', encoding='utf-8') as f:
                    existing_data = json.load(f)
                    existing_count = len(existing_data.get('products', []))
            except:
                existing_count = 0
        
        print(f"   📄 当前文件: products.json ({existing_count} 个)")
        print(f"   🔍 数据完整性: {'✅ 完整' if existing_count == product_count else f'❌ 不完整 ({existing_count}/{product_count})'}")
        print()
        
        analysis_results[category_code] = {
            "name": category_name,
            "dir": dir_name,
            "total_products": product_count,
            "existing_products": existing_count,
            "complete": existing_count == product_count,
            "sample_products": data_list[:5]  # 前5个产品作为样本
        }
    
    print(f"📊 总计:")
    print(f"   🔢 总产品数: {total_products} 个")
    print(f"   ✅ 完整分类: {sum(1 for r in analysis_results.values() if r['complete'])}/5")
    print(f"   ❌ 需要修复: {sum(1 for r in analysis_results.values() if not r['complete'])}/5")
    
    return analysis_results

def generate_status_markdown():
    """生成状态报告markdown文档"""
    
    print(f"\n📝 生成状态报告文档...")
    
    # 分析数据
    results = analyze_products_data()
    
    # 生成markdown内容
    markdown_content = f"""# Mock Data Products 状态报告

**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 📊 数据来源

- **主数据文件**: `mock_data/products/summary_all_products.json`
- **获取时间**: 2026-01-04 19:37:58
- **数据完整性**: ✅ 包含5大产品类别的完整数据

## 📁 目录结构状态

```
mock_data/products/
├── vegetables/          # 蔬菜产品
├── fruits/             # 果品产品  
├── seafood/            # 水产产品
├── livestock/          # 畜产产品
├── grain_oil/          # 粮油产品
├── summary_all_products.json    # 完整产品汇总数据
└── all_categories_summary.json  # 分类汇总（需要更新）
```

## 📈 各类别数据详情

"""
    
    # 添加各类别详情
    for category_code, result in results.items():
        markdown_content += f"""### {category_code}. {result['name']}

- **目录**: `products/{result['dir']}/`
- **总产品数**: {result['total_products']} 个
- **当前文件**: `products.json`
- **当前产品数**: {result['existing_products']} 个
- **状态**: {'✅ 完整' if result['complete'] else '❌ 不完整'}

**样本产品**:
"""
        for product in result['sample_products']:
            markdown_content += f"- {product['name']} (`{product['code']}`)\n"
        markdown_content += "\n"
    
    # 添加问题分析
    incomplete_count = sum(1 for r in results.values() if not r['complete'])
    
    markdown_content += f"""## ⚠️ 问题分析

### 主要问题
- **数据迁移不完整**: 在重新组织文件结构时，只创建了示例数据，没有迁移完整的API响应数据
- **各分类产品数据缺失**: 除了livestock类别外，其他分类的products.json只有3-2个示例产品
- **数据格式不统一**: 
  - 完整数据格式：包含完整的API响应结构
  - 当前分类格式：简化的产品列表格式

### 需要修复的分类
"""
    
    for category_code, result in results.items():
        if not result['complete']:
            markdown_content += f"- **{result['name']}**: 缺失 {result['total_products'] - result['existing_products']} 个产品\n"
    
    markdown_content += f"""
## 🔧 修复建议

### 方案1: 重新生成完整分类文件
从 `summary_all_products.json` 中提取各分类的完整数据，生成标准化的products.json文件

### 方案2: 数据格式标准化
统一所有分类文件的格式，确保：
- 包含完整的API响应数据
- 包含产品列表信息
- 包含元数据（获取时间、分类信息等）

### 方案3: 创建数据同步机制
定期从汇总数据同步各分类数据，确保数据一致性

## 📝 当前JSON文件内容摘要

"""
    
    # 添加当前文件内容摘要
    categories = [
        ("vegetables", "蔬菜"),
        ("fruits", "果品"),
        ("seafood", "水产"), 
        ("livestock", "畜产"),
        ("grain_oil", "粮油")
    ]
    
    for dir_name, category_name in categories:
        file_path = f"mock_data/products/{dir_name}/products.json"
        if os.path.exists(file_path):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if 'products' in data:
                        products = data['products']
                        markdown_content += f"### {category_name} (`{dir_name}/products.json`)\n"
                        markdown_content += f"- **产品数量**: {len(products)} 个\n"
                        markdown_content += f"- **示例产品**: {', '.join([p['name'] for p in products[:3]])}\n\n"
                    else:
                        markdown_content += f"### {category_name} (`{dir_name}/products.json`)\n"
                        markdown_content += f"- **格式**: 完整API响应数据\n"
                        markdown_content += f"- **数据来源**: 农产品行情API\n\n"
            except Exception as e:
                markdown_content += f"### {category_name} (`{dir_name}/products.json`)\n"
                markdown_content += f"- **状态**: ❌ 读取错误 ({e})\n\n"
    
    markdown_content += f"""## 🎯 下一步行动

1. **立即修复**: 重新生成各分类的products.json文件，包含完整的API数据
2. **格式统一**: 统一所有JSON文件的格式和结构
3. **数据验证**: 验证修复后的数据完整性和正确性
4. **文档更新**: 更新README.md中的目录结构说明

---

**注意**: 本报告基于当前文件系统状态生成，如需最新数据请重新运行分析脚本。
"""
    
    # 保存markdown文档
    markdown_file = "mock_data/products/数据状态报告.md"
    with open(markdown_file, 'w', encoding='utf-8') as f:
        f.write(markdown_content)
    
    print(f"✅ 状态报告已保存到: {markdown_file}")
    return markdown_file

def regenerate_products_files():
    """重新生成完整的products文件"""
    
    print(f"\n🔄 开始重新生成products文件...")
    
    # 读取完整数据
    summary_file = "mock_data/products/summary_all_products.json"
    with open(summary_file, 'r', encoding='utf-8') as f:
        summary_data = json.load(f)
    
    # 分类映射
    category_mapping = {
        "1": {"name": "畜产", "dir": "livestock"},
        "2": {"name": "果品", "dir": "fruits"}, 
        "3": {"name": "水产", "dir": "seafood"},
        "4": {"name": "粮油", "dir": "grain_oil"},
        "5": {"name": "蔬菜", "dir": "vegetables"}
    }
    
    for category_code, info in summary_data['data'].items():
        category_info = category_mapping.get(category_code)
        if not category_info:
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
        
        print(f"✅ 重新生成: {category_name} ({len(data_list)} 个产品)")

if __name__ == "__main__":
    analyze_products_data()
    generate_status_markdown()
    regenerate_products_files()