from flask import Flask, render_template, request, jsonify, send_file
import sqlite3
import json
from datetime import datetime, timedelta
import pandas as pd
from io import BytesIO
import os

app = Flask(__name__)

# 获取端口配置（用于部署）
port = int(os.environ.get('PORT', 5000))

# 数据库初始化
def init_db():
    """初始化数据库，创建所有必要的表"""
    conn = sqlite3.connect('vegetable_farm.db')
    cursor = conn.cursor()
    
    # 蔬菜种类表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vegetables (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            variety TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 种植记录表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS plantings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vegetable_id INTEGER,
            planting_date DATE NOT NULL,
            planned_harvest_date DATE,
            actual_harvest_date DATE,
            area REAL,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (vegetable_id) REFERENCES vegetables (id)
        )
    ''')
    
    # 每日市场价格表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS daily_prices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vegetable_id INTEGER,
            price_date DATE NOT NULL,
            price REAL NOT NULL,
            unit TEXT DEFAULT '元/斤',
            market_name TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (vegetable_id) REFERENCES vegetables (id)
        )
    ''')
    
    # 农药使用记录表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS pesticide_usage (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            planting_id INTEGER,
            application_date DATE NOT NULL,
            pesticide_name TEXT NOT NULL,
            dosage REAL NOT NULL,
            unit TEXT DEFAULT '毫升',
            application_method TEXT,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (planting_id) REFERENCES plantings (id)
        )
    ''')
    
    # 采摘记录表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS harvest_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            planting_id INTEGER,
            harvest_date DATE NOT NULL,
            quantity REAL NOT NULL,
            unit TEXT DEFAULT '斤',
            quality_grade TEXT,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (planting_id) REFERENCES plantings (id)
        )
    ''')
    
    conn.commit()
    conn.close()

# 首页路由
@app.route('/')
def index():
    """系统首页"""
    return render_template('index.html')

# 蔬菜管理路由
@app.route('/vegetables')
def vegetables():
    """蔬菜种类管理页面"""
    return render_template('vegetables.html')

# 种植管理路由
@app.route('/plantings')
def plantings():
    """种植记录管理页面"""
    return render_template('plantings.html')

# 价格记录路由
@app.route('/prices')
def prices():
    """价格记录管理页面"""
    return render_template('prices.html')

# 农药使用路由
@app.route('/pesticides')
def pesticides():
    """农药使用记录页面"""
    return render_template('pesticides.html')

# 采摘记录路由
@app.route('/harvests')
def harvests():
    """采摘记录管理页面"""
    return render_template('harvests.html')

# 统计分析路由
@app.route('/statistics')
def statistics():
    """统计分析页面"""
    return render_template('statistics.html')

# API路由 - 获取所有蔬菜
@app.route('/api/vegetables', methods=['GET'])
def get_vegetables():
    """获取所有蔬菜种类"""
    conn = sqlite3.connect('vegetable_farm.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM vegetables ORDER BY name')
    vegetables = cursor.fetchall()
    conn.close()
    
    result = []
    for veg in vegetables:
        result.append({
            'id': veg[0],
            'name': veg[1],
            'variety': veg[2],
            'created_at': veg[3]
        })
    
    return jsonify(result)

# API路由 - 添加蔬菜
@app.route('/api/vegetables', methods=['POST'])
def add_vegetable():
    """添加新的蔬菜种类"""
    data = request.json
    name = data.get('name')
    variety = data.get('variety', '')
    
    if not name:
        return jsonify({'error': '蔬菜名称不能为空'}), 400
    
    conn = sqlite3.connect('vegetable_farm.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute('INSERT INTO vegetables (name, variety) VALUES (?, ?)', (name, variety))
        conn.commit()
        return jsonify({'message': '蔬菜添加成功', 'id': cursor.lastrowid})
    except sqlite3.IntegrityError:
        return jsonify({'error': '该蔬菜已存在'}), 400
    finally:
        conn.close()

# API路由 - 更新蔬菜
@app.route('/api/vegetables/<int:vegetable_id>', methods=['PUT'])
def update_vegetable(vegetable_id):
    """更新蔬菜种类信息"""
    data = request.json
    name = data.get('name')
    variety = data.get('variety', '')
    
    if not name:
        return jsonify({'error': '蔬菜名称不能为空'}), 400
    
    conn = sqlite3.connect('vegetable_farm.db')
    cursor = conn.cursor()
    
    try:
        # 检查蔬菜是否存在
        cursor.execute('SELECT id FROM vegetables WHERE id = ?', (vegetable_id,))
        if not cursor.fetchone():
            return jsonify({'error': '蔬菜不存在'}), 404
        
        # 更新蔬菜信息
        cursor.execute('UPDATE vegetables SET name = ?, variety = ? WHERE id = ?', (name, variety, vegetable_id))
        conn.commit()
        return jsonify({'message': '蔬菜更新成功'})
    except sqlite3.IntegrityError:
        return jsonify({'error': '该蔬菜名称已存在'}), 400
    finally:
        conn.close()

# API路由 - 删除蔬菜
@app.route('/api/vegetables/<int:vegetable_id>', methods=['DELETE'])
def delete_vegetable(vegetable_id):
    """删除蔬菜种类"""
    conn = sqlite3.connect('vegetable_farm.db')
    cursor = conn.cursor()
    
    try:
        # 检查蔬菜是否存在
        cursor.execute('SELECT id FROM vegetables WHERE id = ?', (vegetable_id,))
        if not cursor.fetchone():
            return jsonify({'error': '蔬菜不存在'}), 404
        
        # 检查是否有相关的种植记录
        cursor.execute('SELECT COUNT(*) FROM plantings WHERE vegetable_id = ?', (vegetable_id,))
        if cursor.fetchone()[0] > 0:
            return jsonify({'error': '该蔬菜存在种植记录，无法删除'}), 400
        
        # 删除蔬菜
        cursor.execute('DELETE FROM vegetables WHERE id = ?', (vegetable_id,))
        conn.commit()
        return jsonify({'message': '蔬菜删除成功'})
    finally:
        conn.close()

# API路由 - 获取种植记录
@app.route('/api/plantings', methods=['GET'])
def get_plantings():
    """获取所有种植记录"""
    conn = sqlite3.connect('vegetable_farm.db')
    cursor = conn.cursor()
    cursor.execute('''
        SELECT p.*, v.name as vegetable_name 
        FROM plantings p 
        LEFT JOIN vegetables v ON p.vegetable_id = v.id 
        ORDER BY p.planting_date DESC
    ''')
    plantings = cursor.fetchall()
    conn.close()
    
    result = []
    print('获取种植记录:', plantings)
    for planting in plantings:
        result.append({
            'id': planting[0],
            'vegetable_id': planting[1],
            'planting_date': planting[2],
            'planned_harvest_date': planting[3],
            'actual_harvest_date': planting[4],
            'area': planting[5],
            'notes': planting[6],
            'created_at': planting[7],
            'vegetable_name': planting[10]
        })
    
    return jsonify(result)

# API路由 - 添加种植记录
@app.route('/api/plantings', methods=['POST'])
def add_planting():
    """添加新的种植记录"""
    data = request.json
    
    required_fields = ['vegetable_id', 'planting_date']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field}不能为空'}), 400
    
    conn = sqlite3.connect('vegetable_farm.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO plantings (vegetable_id, planting_date, planned_harvest_date, 
                             actual_harvest_date, area, notes)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (
        data['vegetable_id'],
        data['planting_date'],
        data.get('planned_harvest_date'),
        data.get('actual_harvest_date'),
        data.get('area'),
        data.get('notes')
    ))
    
    conn.commit()
    conn.close()
    
    return jsonify({'message': '种植记录添加成功', 'id': cursor.lastrowid})

# API路由 - 更新种植记录
@app.route('/api/plantings/<int:planting_id>', methods=['PUT'])
def update_planting(planting_id):
    """更新种植记录信息"""
    data = request.json
    
    required_fields = ['vegetable_id', 'planting_date']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field}不能为空'}), 400
    
    conn = sqlite3.connect('vegetable_farm.db')
    cursor = conn.cursor()
    
    try:
        # 检查种植记录是否存在
        cursor.execute('SELECT id FROM plantings WHERE id = ?', (planting_id,))
        if not cursor.fetchone():
            return jsonify({'error': '种植记录不存在'}), 404
        
        # 更新种植记录
        cursor.execute('''
            UPDATE plantings SET 
                vegetable_id = ?, planting_date = ?, planned_harvest_date = ?,
                actual_harvest_date = ?, area = ?, notes = ?
            WHERE id = ?
        ''', (
            data['vegetable_id'],
            data['planting_date'],
            data.get('planned_harvest_date'),
            data.get('actual_harvest_date'),
            data.get('area'),
            data.get('notes'),
            planting_id
        ))
        conn.commit()
        return jsonify({'message': '种植记录更新成功'})
    finally:
        conn.close()

# API路由 - 删除种植记录
@app.route('/api/plantings/<int:planting_id>', methods=['DELETE'])
def delete_planting(planting_id):
    """删除种植记录"""
    conn = sqlite3.connect('vegetable_farm.db')
    cursor = conn.cursor()
    
    try:
        # 检查种植记录是否存在
        cursor.execute('SELECT id FROM plantings WHERE id = ?', (planting_id,))
        if not cursor.fetchone():
            return jsonify({'error': '种植记录不存在'}), 404
        
        # 检查是否有相关的农药使用记录
        cursor.execute('SELECT COUNT(*) FROM pesticide_usage WHERE planting_id = ?', (planting_id,))
        if cursor.fetchone()[0] > 0:
            return jsonify({'error': '该种植记录存在农药使用记录，无法删除'}), 400
        
        # 检查是否有相关的采摘记录
        cursor.execute('SELECT COUNT(*) FROM harvest_records WHERE planting_id = ?', (planting_id,))
        if cursor.fetchone()[0] > 0:
            return jsonify({'error': '该种植记录存在采摘记录，无法删除'}), 400
        
        # 删除种植记录
        cursor.execute('DELETE FROM plantings WHERE id = ?', (planting_id,))
        conn.commit()
        return jsonify({'message': '种植记录删除成功'})
    finally:
        conn.close()

# API路由 - 获取价格记录
@app.route('/api/prices', methods=['GET'])
def get_prices():
    """获取价格记录"""
    vegetable_id = request.args.get('vegetable_id')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    conn = sqlite3.connect('vegetable_farm.db')
    cursor = conn.cursor()
    
    query = '''
        SELECT dp.*, v.name as vegetable_name 
        FROM daily_prices dp 
        JOIN vegetables v ON dp.vegetable_id = v.id 
        WHERE 1=1
    '''
    params = []
    
    if vegetable_id:
        query += ' AND dp.vegetable_id = ?'
        params.append(vegetable_id)
    
    if start_date:
        query += ' AND dp.price_date >= ?'
        params.append(start_date)
    
    if end_date:
        query += ' AND dp.price_date <= ?'
        params.append(end_date)
    
    query += ' ORDER BY dp.price_date DESC'
    
    cursor.execute(query, params)
    prices = cursor.fetchall()
    conn.close()
    
    result = []
    for price in prices:
        result.append({
            'id': price[0],
            'vegetable_id': price[1],
            'price_date': price[2],
            'price': price[3],
            'unit': price[4],
            'market_name': price[5],
            'created_at': price[6],
            'vegetable_name': price[7]
        })
    
    return jsonify(result)

# API路由 - 添加价格记录
@app.route('/api/prices', methods=['POST'])
def add_price():
    """添加价格记录"""
    data = request.json
    
    required_fields = ['vegetable_id', 'price_date', 'price']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field}不能为空'}), 400
    
    conn = sqlite3.connect('vegetable_farm.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO daily_prices (vegetable_id, price_date, price, unit, market_name)
        VALUES (?, ?, ?, ?, ?)
    ''', (
        data['vegetable_id'],
        data['price_date'],
        data['price'],
        data.get('unit', '元/斤'),
        data.get('market_name', '')
    ))
    
    conn.commit()
    conn.close()
    
    return jsonify({'message': '价格记录添加成功', 'id': cursor.lastrowid})

# API路由 - 更新价格记录
@app.route('/api/prices/<int:price_id>', methods=['PUT'])
def update_price(price_id):
    """更新价格记录"""
    data = request.json
    
    required_fields = ['vegetable_id', 'price_date', 'price']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field}不能为空'}), 400
    
    conn = sqlite3.connect('vegetable_farm.db')
    cursor = conn.cursor()
    
    try:
        # 检查价格记录是否存在
        cursor.execute('SELECT id FROM daily_prices WHERE id = ?', (price_id,))
        if not cursor.fetchone():
            return jsonify({'error': '价格记录不存在'}), 404
        
        # 更新价格记录
        cursor.execute('''
            UPDATE daily_prices SET 
                vegetable_id = ?, price_date = ?, price = ?,
                unit = ?, market_name = ?
            WHERE id = ?
        ''', (
            data['vegetable_id'],
            data['price_date'],
            data['price'],
            data.get('unit', '元/斤'),
            data.get('market_name', ''),
            price_id
        ))
        
        conn.commit()
        return jsonify({'message': '价格记录更新成功'})
    finally:
        conn.close()

# API路由 - 删除价格记录
@app.route('/api/prices/<int:price_id>', methods=['DELETE'])
def delete_price(price_id):
    """删除价格记录"""
    conn = sqlite3.connect('vegetable_farm.db')
    cursor = conn.cursor()
    
    try:
        # 检查价格记录是否存在
        cursor.execute('SELECT id FROM daily_prices WHERE id = ?', (price_id,))
        if not cursor.fetchone():
            return jsonify({'error': '价格记录不存在'}), 404
        
        # 删除价格记录
        cursor.execute('DELETE FROM daily_prices WHERE id = ?', (price_id,))
        conn.commit()
        return jsonify({'message': '价格记录删除成功'})
    finally:
        conn.close()

# API路由 - 获取采摘记录
@app.route('/api/harvests', methods=['GET'])
def get_harvests():
    """获取采摘记录"""
    planting_id = request.args.get('planting_id')
    
    conn = sqlite3.connect('vegetable_farm.db')
    cursor = conn.cursor()
    
    query = '''
        SELECT hr.*, v.name as vegetable_name, p.planting_date
        FROM harvest_records hr 
        JOIN plantings p ON hr.planting_id = p.id 
        JOIN vegetables v ON p.vegetable_id = v.id 
        WHERE 1=1
    '''
    params = []
    
    if planting_id:
        query += ' AND hr.planting_id = ?'
        params.append(planting_id)
    
    query += ' ORDER BY hr.harvest_date DESC'
    
    cursor.execute(query, params)
    harvests = cursor.fetchall()
    conn.close()
    
    result = []
    for harvest in harvests:
        result.append({
            'id': harvest[0],
            'planting_id': harvest[1],
            'harvest_date': harvest[2],
            'quantity': harvest[3],
            'unit': harvest[4],
            'quality_grade': harvest[5],
            'notes': harvest[6],
            'created_at': harvest[7],
            'vegetable_name': harvest[8],
            'planting_date': harvest[9]
        })
    
    return jsonify(result)

# API路由 - 添加采摘记录
@app.route('/api/harvests', methods=['POST'])
def add_harvest():
    """添加采摘记录"""
    data = request.json
    
    required_fields = ['planting_id', 'harvest_date', 'quantity']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field}不能为空'}), 400
    
    conn = sqlite3.connect('vegetable_farm.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO harvest_records (planting_id, harvest_date, quantity, unit, quality_grade, notes)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (
        data['planting_id'],
        data['harvest_date'],
        data['quantity'],
        data.get('unit', '斤'),
        data.get('quality_grade'),
        data.get('notes')
    ))
    
    # 更新实际采摘日期到种植记录
    cursor.execute('UPDATE plantings SET actual_harvest_date = ? WHERE id = ?', 
                   (data['harvest_date'], data['planting_id']))
    
    conn.commit()
    conn.close()
    
    return jsonify({'message': '采摘记录添加成功', 'id': cursor.lastrowid})

# API路由 - 更新采摘记录
@app.route('/api/harvests/<int:harvest_id>', methods=['PUT'])
def update_harvest(harvest_id):
    """更新采摘记录"""
    data = request.json
    
    required_fields = ['planting_id', 'harvest_date', 'quantity']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field}不能为空'}), 400
    
    conn = sqlite3.connect('vegetable_farm.db')
    cursor = conn.cursor()
    
    try:
        # 检查采摘记录是否存在
        cursor.execute('SELECT id FROM harvest_records WHERE id = ?', (harvest_id,))
        if not cursor.fetchone():
            return jsonify({'error': '采摘记录不存在'}), 404
        
        # 更新采摘记录
        cursor.execute('''
            UPDATE harvest_records SET 
                planting_id = ?, harvest_date = ?, quantity = ?,
                unit = ?, quality_grade = ?, notes = ?
            WHERE id = ?
        ''', (
            data['planting_id'],
            data['harvest_date'],
            data['quantity'],
            data.get('unit', '斤'),
            data.get('quality_grade'),
            data.get('notes'),
            harvest_id
        ))
        
        conn.commit()
        return jsonify({'message': '采摘记录更新成功'})
    finally:
        conn.close()

# API路由 - 删除采摘记录
@app.route('/api/harvests/<int:harvest_id>', methods=['DELETE'])
def delete_harvest(harvest_id):
    """删除采摘记录"""
    conn = sqlite3.connect('vegetable_farm.db')
    cursor = conn.cursor()
    
    try:
        # 检查采摘记录是否存在
        cursor.execute('SELECT id FROM harvest_records WHERE id = ?', (harvest_id,))
        if not cursor.fetchone():
            return jsonify({'error': '采摘记录不存在'}), 404
        
        # 删除采摘记录
        cursor.execute('DELETE FROM harvest_records WHERE id = ?', (harvest_id,))
        conn.commit()
        return jsonify({'message': '采摘记录删除成功'})
    finally:
        conn.close()

# API路由 - 获取农药使用记录
@app.route('/api/pesticides', methods=['GET'])
def get_pesticides():
    """获取农药使用记录"""
    planting_id = request.args.get('planting_id')
    
    conn = sqlite3.connect('vegetable_farm.db')
    cursor = conn.cursor()
    
    query = '''
        SELECT pu.*, v.name as vegetable_name, p.planting_date, v.id as vegetable_id
        FROM pesticide_usage pu 
        JOIN plantings p ON pu.planting_id = p.id 
        JOIN vegetables v ON p.vegetable_id = v.id 
        WHERE 1=1
    '''
    params = []
    print('获取农药使用记录参数:', query, params)
    if planting_id:
        query += ' AND pu.planting_id = ?'
        params.append(planting_id)
    
    query += ' ORDER BY pu.application_date DESC'
    
    cursor.execute(query, params)
    pesticides = cursor.fetchall()
    conn.close()
    print('获取农药使用记录结果:', pesticides)
    result = []
    for pesticide in pesticides:
        result.append({
            'id': pesticide[0],
            'planting_id': pesticide[1],
            'application_date': pesticide[2],
            'pesticide_name': pesticide[3],
            'dosage': pesticide[4],
            'unit': pesticide[5],
            'application_method': pesticide[6],
            'notes': pesticide[7],
            'created_at': pesticide[8],
            'vegetable_name': pesticide[11],
            'planting_date': pesticide[12],
            'vegetable_id': pesticide[13]
        })
    
    return jsonify(result)

# API路由 - 添加农药使用记录
@app.route('/api/pesticides', methods=['POST'])
def add_pesticide():
    """添加农药使用记录"""
    data = request.json
    
    required_fields = ['planting_id', 'application_date', 'pesticide_name', 'dosage']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field}不能为空'}), 400
    
    conn = sqlite3.connect('vegetable_farm.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO pesticide_usage (planting_id, application_date, pesticide_name, 
                                   dosage, unit, application_method, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (
        data['planting_id'],
        data['application_date'],
        data['pesticide_name'],
        data['dosage'],
        data.get('unit', '毫升'),
        data.get('application_method'),
        data.get('notes')
    ))
    
    conn.commit()
    conn.close()
    
    return jsonify({'message': '农药使用记录添加成功', 'id': cursor.lastrowid})

# API路由 - 更新农药使用记录
@app.route('/api/pesticides/<int:pesticide_id>', methods=['PUT'])
def update_pesticide(pesticide_id):
    """更新农药使用记录"""
    data = request.json
    
    required_fields = ['planting_id', 'application_date', 'pesticide_name', 'dosage']
    for field in required_fields:
        if not data.get(field):
            return jsonify({'error': f'{field}不能为空'}), 400
    
    conn = sqlite3.connect('vegetable_farm.db')
    cursor = conn.cursor()
    
    try:
        # 检查农药使用记录是否存在
        cursor.execute('SELECT id FROM pesticide_usage WHERE id = ?', (pesticide_id,))
        if not cursor.fetchone():
            return jsonify({'error': '农药使用记录不存在'}), 404
        
        # 更新农药使用记录
        cursor.execute('''
            UPDATE pesticide_usage SET 
                planting_id = ?, application_date = ?, pesticide_name = ?,
                dosage = ?, unit = ?, application_method = ?, notes = ?
            WHERE id = ?
        ''', (
            data['planting_id'],
            data['application_date'],
            data['pesticide_name'],
            data['dosage'],
            data.get('unit', '毫升'),
            data.get('application_method'),
            data.get('notes'),
            pesticide_id
        ))
        
        conn.commit()
        return jsonify({'message': '农药使用记录更新成功'})
    finally:
        conn.close()

# API路由 - 删除农药使用记录
@app.route('/api/pesticides/<int:pesticide_id>', methods=['DELETE'])
def delete_pesticide(pesticide_id):
    """删除农药使用记录"""
    conn = sqlite3.connect('vegetable_farm.db')
    cursor = conn.cursor()
    
    try:
        # 检查农药使用记录是否存在
        cursor.execute('SELECT id FROM pesticide_usage WHERE id = ?', (pesticide_id,))
        if not cursor.fetchone():
            return jsonify({'error': '农药使用记录不存在'}), 404
        
        # 删除农药使用记录
        cursor.execute('DELETE FROM pesticide_usage WHERE id = ?', (pesticide_id,))
        conn.commit()
        return jsonify({'message': '农药使用记录删除成功'})
    finally:
        conn.close()

@app.route('/api/statistics')
def get_statistics():
    """获取统计分析数据"""
    stat_type = request.args.get('type', 'daily')  # daily, weekly, monthly
    vegetable_id = request.args.get('vegetable_id')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    conn = sqlite3.connect('vegetable_farm.db')
    conn.row_factory = sqlite3.Row
    
    if stat_type == 'daily':
        query = '''
            SELECT 
                hr.harvest_date as date,
                v.name as vegetable_name,
                SUM(hr.quantity) as total_quantity,
                ROUND(COALESCE(AVG(dp.price), (SELECT AVG(price) FROM daily_prices dp2 WHERE dp2.vegetable_id = v.id AND dp2.price_date <= hr.harvest_date ORDER BY dp2.price_date DESC LIMIT 1)), 2) as avg_price,
                ROUND(SUM(hr.quantity) * COALESCE(AVG(dp.price), (SELECT AVG(price) FROM daily_prices dp2 WHERE dp2.vegetable_id = v.id AND dp2.price_date <= hr.harvest_date ORDER BY dp2.price_date DESC LIMIT 1)), 2) as total_value
            FROM harvest_records hr
            JOIN plantings p ON hr.planting_id = p.id
            JOIN vegetables v ON p.vegetable_id = v.id
            LEFT JOIN daily_prices dp ON v.id = dp.vegetable_id AND dp.price_date = hr.harvest_date
            WHERE 1=1
        '''
        params = []
        if vegetable_id:
            query += ' AND v.id = ?'
            params.append(vegetable_id)
        if start_date:
            query += ' AND hr.harvest_date >= ?'
            params.append(start_date)
        if end_date:
            query += ' AND hr.harvest_date <= ?'
            params.append(end_date)
        
        query += ' GROUP BY hr.harvest_date, v.id ORDER BY hr.harvest_date DESC'
        
    elif stat_type == 'weekly':
        query = '''
            SELECT 
                strftime('%Y-%W', hr.harvest_date) as date,
                v.name as vegetable_name,
                SUM(hr.quantity) as total_quantity,
                ROUND(COALESCE(AVG(dp.price), (SELECT AVG(price) FROM daily_prices dp2 WHERE dp2.vegetable_id = v.id AND dp2.price_date <= hr.harvest_date ORDER BY dp2.price_date DESC LIMIT 1)), 2) as avg_price,
                ROUND(SUM(hr.quantity) * COALESCE(AVG(dp.price), (SELECT AVG(price) FROM daily_prices dp2 WHERE dp2.vegetable_id = v.id AND dp2.price_date <= hr.harvest_date ORDER BY dp2.price_date DESC LIMIT 1)), 2) as total_value
            FROM harvest_records hr
            JOIN plantings p ON hr.planting_id = p.id
            JOIN vegetables v ON p.vegetable_id = v.id
            LEFT JOIN daily_prices dp ON v.id = dp.vegetable_id AND dp.price_date = hr.harvest_date
            WHERE 1=1
        '''
        params = []
        if vegetable_id:
            query += ' AND v.id = ?'
            params.append(vegetable_id)
        if start_date:
            query += ' AND hr.harvest_date >= ?'
            params.append(start_date)
        if end_date:
            query += ' AND hr.harvest_date <= ?'
            params.append(end_date)
        
        query += ' GROUP BY strftime("%Y-%W", hr.harvest_date), v.id ORDER BY date DESC'
        
    else:  # monthly
        query = '''
            SELECT 
                strftime('%Y-%m', hr.harvest_date) as date,
                v.name as vegetable_name,
                SUM(hr.quantity) as total_quantity,
                ROUND(COALESCE(AVG(dp.price), (SELECT AVG(price) FROM daily_prices dp2 WHERE dp2.vegetable_id = v.id AND dp2.price_date <= hr.harvest_date ORDER BY dp2.price_date DESC LIMIT 1)), 2) as avg_price,
                ROUND(SUM(hr.quantity) * COALESCE(AVG(dp.price), (SELECT AVG(price) FROM daily_prices dp2 WHERE dp2.vegetable_id = v.id AND dp2.price_date <= hr.harvest_date ORDER BY dp2.price_date DESC LIMIT 1)), 2) as total_value
            FROM harvest_records hr
            JOIN plantings p ON hr.planting_id = p.id
            JOIN vegetables v ON p.vegetable_id = v.id
            LEFT JOIN daily_prices dp ON v.id = dp.vegetable_id AND dp.price_date = hr.harvest_date
            WHERE 1=1
        '''
        params = []
        if vegetable_id:
            query += ' AND v.id = ?'
            params.append(vegetable_id)
        if start_date:
            query += ' AND hr.harvest_date >= ?'
            params.append(start_date)
        if end_date:
            query += ' AND hr.harvest_date <= ?'
            params.append(end_date)
        
        query += ' GROUP BY strftime("%Y-%m", hr.harvest_date), v.id ORDER BY date DESC'
    
    cursor = conn.cursor()
    cursor.execute(query, params)
    results = [dict(row) for row in cursor.fetchall()]
    
    conn.close()
    
    # 计算总结数据
    total_quantity = sum(r['total_quantity'] or 0 for r in results)
    total_value = sum(r['total_value'] or 0 for r in results)
    avg_price = total_value / total_quantity if total_quantity > 0 else 0
    
    summary = {
        'total_quantity': round(total_quantity, 2),
        'total_value': round(total_value, 2),
        'avg_price': round(avg_price, 2),
        'record_count': len(results)
    }
    
    return jsonify({
        'data': results,
        'summary': summary
    })

# API路由 - 导出数据
@app.route('/api/export', methods=['GET'])
def export_data():
    """导出数据"""
    export_type = request.args.get('type', 'harvests')  # harvests, prices, plantings
    format_type = request.args.get('format', 'excel')  # excel, csv
    
    conn = sqlite3.connect('vegetable_farm.db')
    
    if export_type == 'harvests':
        query = '''
            SELECT 
                hr.harvest_date as 采摘日期,
                v.name as 蔬菜名称,
                hr.quantity as 采摘数量,
                hr.unit as 单位,
                hr.quality_grade as 质量等级,
                hr.notes as 备注,
                p.planting_date as 种植日期
            FROM harvest_records hr
            JOIN plantings p ON hr.planting_id = p.id
            JOIN vegetables v ON p.vegetable_id = v.id
            ORDER BY hr.harvest_date DESC
        '''
    elif export_type == 'prices':
        query = '''
            SELECT 
                dp.price_date as 日期,
                v.name as 蔬菜名称,
                dp.price as 价格,
                dp.unit as 单位,
                dp.market_name as 市场名称
            FROM daily_prices dp
            JOIN vegetables v ON dp.vegetable_id = v.id
            ORDER BY dp.price_date DESC
        '''
    else:  # plantings
        query = '''
            SELECT 
                p.planting_date as 种植日期,
                v.name as 蔬菜名称,
                p.planned_harvest_date as 计划采摘日期,
                p.actual_harvest_date as 实际采摘日期,
                p.area as 种植面积,
                p.notes as 备注
            FROM plantings p
            JOIN vegetables v ON p.vegetable_id = v.id
            ORDER BY p.planting_date DESC
        '''
    
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    # 创建文件
    if format_type == 'excel':
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='数据', index=False)
        output.seek(0)
        
        filename = f'{export_type}_{datetime.now().strftime("%Y%m%d")}.xlsx'
        return send_file(output, download_name=filename, as_attachment=True)
    else:  # csv
        output = BytesIO()
        df.to_csv(output, index=False, encoding='utf-8-sig')
        output.seek(0)
        
        filename = f'{export_type}_{datetime.now().strftime("%Y%m%d")}.csv'
        return send_file(output, download_name=filename, as_attachment=True)

# API路由 - 导出统计分析报表
@app.route('/api/export-statistics', methods=['GET'])
def export_statistics():
    """导出统计分析报表"""
    stat_type = request.args.get('type', 'daily')  # daily, weekly, monthly
    vegetable_id = request.args.get('vegetable_id')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    format_type = request.args.get('format', 'excel')  # excel, csv
    
    # 获取统计数据（复用统计查询逻辑）
    conn = sqlite3.connect('vegetable_farm.db')
    
    if stat_type == 'daily':
        query = '''
            SELECT 
                hr.harvest_date as 统计日期,
                v.name as 蔬菜名称,
                SUM(hr.quantity) as 总产量,
                COALESCE(AVG(dp.price), (
                    SELECT AVG(price) 
                    FROM daily_prices dp2 
                    WHERE dp2.vegetable_id = v.id 
                    AND dp2.price_date <= hr.harvest_date 
                    ORDER BY dp2.price_date DESC LIMIT 1
                )) as 平均价格,
                ROUND(SUM(hr.quantity) * COALESCE(AVG(dp.price), (
                    SELECT AVG(price) 
                    FROM daily_prices dp2 
                    WHERE dp2.vegetable_id = v.id 
                    AND dp2.price_date <= hr.harvest_date 
                    ORDER BY dp2.price_date DESC LIMIT 1
                )), 2) as 总产值
            FROM harvest_records hr
            JOIN plantings p ON hr.planting_id = p.id
            JOIN vegetables v ON p.vegetable_id = v.id
            LEFT JOIN daily_prices dp ON v.id = dp.vegetable_id AND dp.price_date = hr.harvest_date
            WHERE 1=1
        '''
    elif stat_type == 'weekly':
        query = '''
            SELECT 
                strftime('%Y-%W', hr.harvest_date) as 统计周,
                v.name as 蔬菜名称,
                SUM(hr.quantity) as 总产量,
                COALESCE(AVG(dp.price), (
                    SELECT AVG(price) 
                    FROM daily_prices dp2 
                    WHERE dp2.vegetable_id = v.id 
                    AND dp2.price_date >= date(hr.harvest_date, 'weekday 0', '-6 days') 
                    AND dp2.price_date <= date(hr.harvest_date, 'weekday 0')
                    LIMIT 1
                )) as 平均价格,
                ROUND(SUM(hr.quantity) * COALESCE(AVG(dp.price), (
                    SELECT AVG(price) 
                    FROM daily_prices dp2 
                    WHERE dp2.vegetable_id = v.id 
                    AND dp2.price_date >= date(hr.harvest_date, 'weekday 0', '-6 days') 
                    AND dp2.price_date <= date(hr.harvest_date, 'weekday 0')
                    LIMIT 1
                )), 2) as 总产值
            FROM harvest_records hr
            JOIN plantings p ON hr.planting_id = p.id
            JOIN vegetables v ON p.vegetable_id = v.id
            LEFT JOIN daily_prices dp ON v.id = dp.vegetable_id 
                AND dp.price_date >= date(hr.harvest_date, 'weekday 0', '-6 days')
                AND dp.price_date <= date(hr.harvest_date, 'weekday 0')
            WHERE 1=1
        '''
    else:  # monthly
        query = '''
            SELECT 
                strftime('%Y-%m', hr.harvest_date) as 统计月份,
                v.name as 蔬菜名称,
                SUM(hr.quantity) as 总产量,
                COALESCE(AVG(dp.price), (
                    SELECT AVG(price) 
                    FROM daily_prices dp2 
                    WHERE dp2.vegetable_id = v.id 
                    AND strftime('%Y-%m', dp2.price_date) = strftime('%Y-%m', hr.harvest_date)
                    LIMIT 1
                )) as 平均价格,
                ROUND(SUM(hr.quantity) * COALESCE(AVG(dp.price), (
                    SELECT AVG(price) 
                    FROM daily_prices dp2 
                    WHERE dp2.vegetable_id = v.id 
                    AND strftime('%Y-%m', dp2.price_date) = strftime('%Y-%m', hr.harvest_date)
                    LIMIT 1
                )), 2) as 总产值
            FROM harvest_records hr
            JOIN plantings p ON hr.planting_id = p.id
            JOIN vegetables v ON p.vegetable_id = v.id
            LEFT JOIN daily_prices dp ON v.id = dp.vegetable_id 
                AND strftime('%Y-%m', dp.price_date) = strftime('%Y-%m', hr.harvest_date)
            WHERE 1=1
        '''
    
    params = []
    
    if vegetable_id:
        query += ' AND v.id = ?'
        params.append(vegetable_id)
    
    if start_date:
        query += ' AND hr.harvest_date >= ?'
        params.append(start_date)
    
    if end_date:
        query += ' AND hr.harvest_date <= ?'
        params.append(end_date)
    
    # 根据统计类型设置正确的 GROUP BY 和 ORDER BY
    if stat_type == 'daily':
        query += ' GROUP BY hr.harvest_date, v.name ORDER BY hr.harvest_date DESC'
    elif stat_type == 'weekly':
        query += ' GROUP BY strftime(\'%Y-%W\', hr.harvest_date), v.name ORDER BY strftime(\'%Y-%W\', hr.harvest_date) DESC'
    else:  # monthly
        query += ' GROUP BY strftime(\'%Y-%m\', hr.harvest_date), v.name ORDER BY strftime(\'%Y-%m\', hr.harvest_date) DESC'
    
    try:
        df = pd.read_sql_query(query, conn, params=params)
    except Exception as e:
        print(f"数据库查询错误: {e}")
        return jsonify({'error': f'查询数据失败: {str(e)}'}), 500
    
    # 添加统计摘要信息
    if not df.empty:
        # 计算汇总数据，处理NaN值
        df = df.fillna(0)
        total_quantity = df['总产量'].sum()
        avg_price = (df['总产值'].sum() / total_quantity) if total_quantity > 0 else 0
        total_value = df['总产值'].sum()
        harvest_count = len(df)
        vegetable_count = df['蔬菜名称'].nunique()
        
        # 创建汇总信息
        date_column = '统计日期' if stat_type == 'daily' else ('统计周' if stat_type == 'weekly' else '统计月份')
        summary_data = {
            date_column: ['总计'],
            '蔬菜名称': ['全部蔬菜'],
            '总产量': [round(total_quantity, 2)],
            '平均价格': [round(avg_price, 2)],
            '总产值': [round(total_value, 2)]
        }
        summary_df = pd.DataFrame(summary_data)
        
        # 确保列顺序一致
        df = df[[date_column, '蔬菜名称', '总产量', '平均价格', '总产值']]
        summary_df = summary_df[[date_column, '蔬菜名称', '总产量', '平均价格', '总产值']]
        
        # 合并数据
        df = pd.concat([summary_df, df], ignore_index=True)
    else:
        # 如果没有数据，返回空的DataFrame但保持正确的列结构
        if stat_type == 'daily':
            df = pd.DataFrame(columns=['统计日期', '蔬菜名称', '总产量', '平均价格', '总产值'])
        elif stat_type == 'weekly':
            df = pd.DataFrame(columns=['统计周', '蔬菜名称', '总产量', '平均价格', '总产值'])
        else:  # monthly
            df = pd.DataFrame(columns=['统计月份', '蔬菜名称', '总产量', '平均价格', '总产值'])
    
    conn.close()
    
    # 创建文件
    stat_type_cn = {'daily': '日统计', 'weekly': '周统计', 'monthly': '月统计'}
    format_type_cn = {'excel': 'Excel', 'csv': 'CSV'}
    
    # 构建文件名
    current_date = datetime.now().strftime("%Y%m%d")
    filename_prefix = f'蔬菜种植统计分析_{stat_type_cn.get(stat_type, stat_type)}_{current_date}'
    
    if format_type == 'excel':
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            # 写入统计报表
            df.to_excel(writer, sheet_name='统计分析报表', index=False)
            
            # 添加汇总表
            if not df.empty:
                # 动态获取日期列名
                date_column = '统计日期' if stat_type == 'daily' else ('统计周' if stat_type == 'weekly' else '统计月份')
                
                summary_data = {
                    '统计摘要项': ['统计类型', '统计周期', '总产量(公斤)', '平均价格(元/公斤)', '总产值(元)', '记录数量', '涉及蔬菜种类'],
                    '数值': [
                        stat_type_cn.get(stat_type, stat_type),
                        f'{start_date or "全部"} 至 {end_date or "全部"}',
                        df['总产量'].iloc[0],
                        df['平均价格'].iloc[0],
                        df['总产值'].iloc[0],
                        harvest_count,
                        vegetable_count
                    ]
                }
                summary_df = pd.DataFrame(summary_data)
                summary_df.to_excel(writer, sheet_name='汇总信息', index=False)
        
        output.seek(0)
        filename = f'{filename_prefix}.xlsx'
        return send_file(output, download_name=filename, as_attachment=True)
    else:  # csv
        output = BytesIO()
        df.to_csv(output, index=False, encoding='utf-8-sig')
        output.seek(0)
        
        filename = f'{filename_prefix}.csv'
        return send_file(output, download_name=filename, as_attachment=True)

if __name__ == '__main__':
    # 初始化数据库
    init_db()
    
    # 获取环境配置
    debug_mode = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    
    # 启动应用
    app.run(debug=debug_mode, host='0.0.0.0', port=port)