# 蔬菜种植管理系统 - 部署指南

## 📋 项目概述

蔬菜种植管理系统是一个基于Flask的Web应用，支持蔬菜种植管理、统计分析、报表导出等功能。

## 🚀 快速部署选项

### 选项1：Railway（推荐，最简单）

Railway提供免费的Web部署，非常适合这个项目。

**步骤：**
1. **准备代码**
   ```bash
   # 确保所有文件都在项目根目录
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin <your-github-repo-url>
   git push -u origin main
   ```

2. **部署到Railway**
   - 访问 https://railway.app
   - 用GitHub账号登录
   - 点击"New Project" → "Deploy from GitHub repo"
   - 选择您的仓库
   - Railway会自动检测并部署

3. **访问应用**
   - Railway会提供一个访问URL
   - 您的应用就部署完成了！

---

### 选项2：Render

Render也提供免费层，适合静态和动态应用。

**步骤：**
1. **推送代码到GitHub**
2. **在Render创建Web Service**
   - 访问 https://render.com
   - 连接GitHub仓库
   - 选择"Web Service"
   - 构建设置：
     - Build Command: `pip install -r requirements.txt`
     - Start Command: `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2`
   - 环境变量：
     - 添加 `PORT=5000`
     - 添加 `FLASK_ENV=production`
3. **部署**

---

### 选项3：云服务器部署（推荐长期使用）

#### 阿里云/腾讯云轻量服务器

**购买建议：**
- 配置：1核2G内存
- 系统：Ubuntu 20.04
- 价格：约30-50元/月

**部署步骤：**

```bash
# 1. 连接服务器
ssh root@your-server-ip

# 2. 更新系统
apt update && apt upgrade -y

# 3. 安装Python和依赖
apt install -y python3 python3-pip nginx

# 4. 上传项目文件
# 方法1: 使用scp
scp -r . root@your-server-ip:/var/www/vegetable-farm/

# 方法2: 使用git
cd /var/www
git clone <your-repo-url> vegetable-farm
cd vegetable-farm

# 5. 安装依赖
pip3 install -r requirements.txt

# 6. 配置Nginx
nano /etc/nginx/sites-available/vegetable-farm
```

**Nginx配置内容：**
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

```bash
# 7. 启用站点
ln -s /etc/nginx/sites-available/vegetable-farm /etc/nginx/sites-enabled/
nginx -t
systemctl reload nginx

# 8. 使用PM2管理应用
npm install -g pm2
pm2 start app.py --name "vegetable-farm" --interpreter python3
pm2 startup
pm2 save
```

---

### 选项4：Docker部署

**使用Docker Compose（推荐）：**

```bash
# 1. 确保已安装Docker和Docker Compose
docker --version
docker-compose --version

# 2. 构建并启动
docker-compose up -d

# 3. 查看状态
docker-compose ps
docker-compose logs -f
```

**使用Docker单独部署：**

```bash
# 构建镜像
docker build -t vegetable-farm .

# 运行容器
docker run -d \
  --name vegetable-farm-app \
  -p 5000:5000 \
  -v $(pwd)/data:/app/data \
  vegetable-farm
```

---

## 🔧 配置说明

### 环境变量配置

在部署平台设置以下环境变量：

```bash
# 基本配置
FLASK_ENV=production
FLASK_DEBUG=False
PORT=5000

# 可选配置
SECRET_KEY=your-secret-key-here  # 生产环境请更改
```

### 数据库管理

**备份数据：**
```bash
python migrate.py backup
```

**恢复数据：**
```bash
python migrate.py restore backup_file.db
```

**迁移到生产环境：**
```bash
python migrate.py migrate
```

---

## 📁 项目文件结构

```
vegetable-farm/
├── app.py                 # 主应用文件
├── requirements.txt       # Python依赖
├── Procfile              # 平台部署配置
├── Dockerfile            # Docker配置
├── docker-compose.yml    # Docker Compose配置
├── migrate.py            # 数据库迁移脚本
├── templates/            # HTML模板
├── static/              # 静态文件
├── data/                # 数据库文件目录
├── backups/             # 备份目录
└── logs/                # 日志目录
```

---

## 🛠️ 故障排除

### 常见问题

1. **端口冲突**
   ```bash
   # 检查端口占用
   netstat -tulpn | grep :5000
   ```

2. **权限问题**
   ```bash
   # 修复文件权限
   chmod +x migrate.py
   chown -R www-data:www-data /var/www/vegetable-farm
   ```

3. **依赖安装失败**
   ```bash
   # 升级pip
   pip3 install --upgrade pip
   # 清理缓存
   pip3 cache purge
   ```

### 日志查看

```bash
# 应用日志
tail -f logs/app.log

# Docker日志
docker-compose logs -f

# 系统日志
journalctl -u vegetable-farm -f
```

---

## 🔒 安全建议

1. **更改默认密钥**
   ```bash
   export SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")
   ```

2. **配置HTTPS**
   - 使用Let's Encrypt免费SSL证书
   - 配置Nginx SSL

3. **定期备份**
   ```bash
   # 添加到crontab
   0 2 * * * cd /var/www/vegetable-farm && python migrate.py backup
   ```

4. **防火墙配置**
   ```bash
   ufw enable
   ufw allow 22    # SSH
   ufw allow 80    # HTTP
   ufw allow 443   # HTTPS
   ```

---

## 📞 支持

如果在部署过程中遇到问题，请：

1. 检查日志文件
2. 确认环境变量设置
3. 验证数据库文件权限
4. 检查端口占用情况

---

## 🎯 推荐部署流程

**新手推荐：Railway**
1. 推送代码到GitHub
2. 在Railway部署
3. 完成！

**有技术背景：云服务器**
1. 购买云服务器
2. 配置Nginx + PM2
3. 配置域名和SSL

**Docker爱好者：Docker部署**
1. 使用docker-compose
2. 配置数据持久化
3. 配置反向代理