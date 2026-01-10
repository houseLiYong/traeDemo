# Mock Data 文件结构说明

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
