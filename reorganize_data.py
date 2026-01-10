#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
重新组织mock_data文件层次结构
"""

import os
import shutil
import json

def reorganize_data_structure():
    """重新组织数据文件结构"""
    
    base_dir = "mock_data"
    
    # 创建新的目录结构
    print("📁 创建新的目录结构...")
    
    # 确保products主目录存在
    products_dir = os.path.join(base_dir, "products")
    os.makedirs(products_dir, exist_ok=True)
    
    # 创建各个类别的子目录
    categories = {
        "vegetables": "蔬菜",
        "fruits": "果品", 
        "seafood": "水产",
        "livestock": "畜产",
        "grain_oil": "粮油"
    }
    
    for category, chinese_name in categories.items():
        category_dir = os.path.join(products_dir, category)
        os.makedirs(category_dir, exist_ok=True)
        print(f"  ✅ 创建目录: {category_dir}")
    
    # 创建prices下的更详细分类
    print("\n📊 优化prices目录结构...")
    prices_dir = os.path.join(base_dir, "prices")
    
    # 创建按地区分类的目录
    regions = {
        "east_china": "华东地区",
        "south_china": "华南地区", 
        "north_china": "华北地区",
        "central_china": "华中地区",
        "southwest_china": "西南地区",
        "northwest_china": "西北地区",
        "northeast_china": "东北地区"
    }
    
    for region_code, region_name in regions.items():
        region_dir = os.path.join(prices_dir, "by_region", region_code)
        os.makedirs(region_dir, exist_ok=True)
        print(f"  ✅ 创建目录: {region_dir}")
    
    # 创建按产品分类的目录
    os.makedirs(os.path.join(prices_dir, "by_product"), exist_ok=True)
    print(f"  ✅ 创建目录: {os.path.join(prices_dir, 'by_product')}")
    
    # 创建reports目录用于分析报告
    reports_dir = os.path.join(base_dir, "reports")
    os.makedirs(reports_dir, exist_ok=True)
    print(f"  ✅ 创建目录: {reports_dir}")
    
    print("\n🔄 重新组织现有文件...")
    
    # 重新命名并移动summary文件
    summary_file = os.path.join(base_dir, "summary_all_products.json")
    if os.path.exists(summary_file):
        new_summary_file = os.path.join(products_dir, "all_categories_summary.json")
        shutil.move(summary_file, new_summary_file)
        print(f"  ✅ 移动: summary_all_products.json → all_categories_summary.json")
    
    # 移动价格分析报告到reports目录
    analysis_file = os.path.join(prices_dir, "price_analysis_report.json")
    if os.path.exists(analysis_file):
        new_analysis_file = os.path.join(reports_dir, "price_analysis_report.json")
        shutil.move(analysis_file, new_analysis_file)
        print(f"  ✅ 移动: price_analysis_report.json → reports/")
    
    print("\n📝 创建目录说明文件...")
    
    # 创建README文件
    readme_content = """# Mock Data 文件结构说明

## 目录结构

```
mock_data/
├── products/                    # 产品数据
│   ├── vegetables/             # 蔬菜产品数据
│   │   └── products.json
│   ├── fruits/                 # 果品产品数据
│   │   └── products.json
│   ├── seafood/                # 水产产品数据
│   │   └── products.json
│   ├── livestock/              # 畜产产品数据
│   │   └── products.json
│   ├── grain_oil/              # 粮油产品数据
│   │   └── products.json
│   └── all_categories_summary.json  # 所有类别汇总
├── prices/                     # 价格数据
│   ├── by_region/              # 按地区分类的价格数据
│   │   ├── east_china/         # 华东地区
│   │   ├── south_china/        # 华南地区
│   │   ├── north_china/        # 华北地区
│   │   ├── central_china/      # 华中地区
│   │   ├── southwest_china/    # 西南地区
│   │   ├── northwest_china/    # 西北地区
│   │   └── northeast_china/    # 东北地区
│   ├── by_product/             # 按产品分类的价格数据
│   ├── all_area_prices_summary.json  # 所有地区价格汇总
│   └── individual_price_*.json        # 各个产品价格文件
└── reports/                    # 分析报告
    └── price_analysis_report.json     # 价格分析报告
```

## 数据说明

### products/
包含各类农产品的产品编码和基本信息，按产品类别组织。

### prices/
包含从农产品行情API获取的价格数据，支持按地区和产品分类查看。

### reports/
包含数据分析和报告文件。

## 使用方法

1. 从农产品行情API获取数据后，数据会自动保存到相应目录
2. 可以按类别或地区查看价格信息
3. 分析报告提供数据统计和洞察
"""
    
    readme_file = os.path.join(base_dir, "README.md")
    with open(readme_file, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    print(f"  ✅ 创建: README.md")
    
    print("\n🎉 文件结构重组完成！")

def create_sample_data():
    """创建示例数据结构"""
    
    print("\n📋 创建示例数据文件...")
    
    # 创建蔬菜产品示例数据
    vegetables_data = {
        "category": "蔬菜",
        "category_code": "5",
        "description": "蔬菜类农产品",
        "products": [
            {
                "code": "5wan_dou",
                "name": "豌豆",
                "genus_code": "5",
                "genus": "蔬菜"
            },
            {
                "code": "5xi_lan_hua", 
                "name": "西兰花",
                "genus_code": "5",
                "genus": "蔬菜"
            },
            {
                "code": "5sheng_cai",
                "name": "生菜", 
                "genus_code": "5",
                "genus": "蔬菜"
            }
        ]
    }
    
    products_dir = "mock_data/products/vegetables"
    with open(os.path.join(products_dir, "products.json"), 'w', encoding='utf-8') as f:
        json.dump(vegetables_data, f, ensure_ascii=False, indent=2)
    print(f"  ✅ 创建: products/vegetables/products.json")
    
    # 创建果品产品示例数据
    fruits_data = {
        "category": "果品",
        "category_code": "2", 
        "description": "水果类农产品",
        "products": [
            {
                "code": "2ping_guo",
                "name": "苹果",
                "genus_code": "2",
                "genus": "果品"
            },
            {
                "code": "2cheng_zi",
                "name": "橙子",
                "genus_code": "2", 
                "genus": "果品"
            }
        ]
    }
    
    products_dir = "mock_data/products/fruits"
    with open(os.path.join(products_dir, "products.json"), 'w', encoding='utf-8') as f:
        json.dump(fruits_data, f, ensure_ascii=False, indent=2)
    print(f"  ✅ 创建: products/fruits/products.json")
    
    # 创建所有类别汇总示例
    summary_data = {
        "last_updated": "2026-01-04 19:50:00",
        "total_categories": 5,
        "categories": [
            {
                "category": "蔬菜",
                "category_code": "5",
                "product_count": 3,
                "file_path": "products/vegetables/products.json"
            },
            {
                "category": "果品", 
                "category_code": "2",
                "product_count": 2,
                "file_path": "products/fruits/products.json"
            }
        ]
    }
    
    products_dir = "mock_data/products"
    with open(os.path.join(products_dir, "all_categories_summary.json"), 'w', encoding='utf-8') as f:
        json.dump(summary_data, f, ensure_ascii=False, indent=2)
    print(f"  ✅ 创建: products/all_categories_summary.json")

if __name__ == "__main__":
    reorganize_data_structure()
    create_sample_data()