# 股票复盘系统 - 使用指南

## 🎯 系统概述

股票复盘系统是一个专业的股票交易记录管理、复盘分析和观察池管理工具，提供命令行和Web两种界面。

## 📦 系统架构

### 文件结构
```
stock_review/
├── 命令行工具
│   ├── main.py          # 交互式命令行界面
│   ├── cli.py           # 命令行工具
│   ├── start.py         # 启动脚本
│   └── test_system.py   # 系统测试
│
├── Web应用
│   ├── web/main.py      # Web应用主入口
│   ├── web/base_page.py # 页面基类
│   └── web/pages/       # 页面组件
│       ├── dashboard.py # 仪表盘
│       ├── trades.py    # 交易记录
│       ├── watchlist.py # 观察池
│       ├── review.py    # 复盘便签
│       ├── analysis.py  # 统计分析
│       └── settings.py  # 系统设置
│
├── 核心模块
│   ├── config.py        # 配置管理
│   ├── utils.py         # 工具函数
│   └── StockReviewSystem类 # 系统核心
│
├── 数据文件
│   ├── stock_review.db  # SQLite数据库
│   ├── example_trades.csv # 示例数据
│   └── requirements.txt # 依赖列表
│
└── 文档
    ├── README.md        # 主文档
    ├── 项目总结.md      # 项目总结
    └── 使用指南.md      # 本文件
```

## 🚀 快速开始

### 1. 安装依赖
```bash
# 安装所有依赖
pip install pandas openpyxl streamlit plotly

# 或从requirements.txt安装
pip install -r requirements.txt
```

### 2. 启动系统

#### 方式一：使用启动向导
```bash
cd stock_review
python start.py
```

#### 方式二：命令行工具
```bash
cd stock_review

# 查看帮助
python cli.py --help

# 导入示例数据
python cli.py import example_trades.csv

# 查看统计
python cli.py stats
```

#### 方式三：Web应用
```bash
cd stock_review

# 使用启动脚本
python run_web.py

# 或直接运行
streamlit run web/main.py
```

## 📱 功能详解

### 1. 交易记录管理
- **导入功能**：支持CSV、Excel、JSON格式
- **添加功能**：手动添加单笔交易
- **查看功能**：按股票、日期、操作类型筛选
- **模板下载**：提供标准模板文件

### 2. 观察池管理
- **活跃观察池**：当前关注的股票
- **历史观察池**：已清仓的股票
- **分类管理**：按投资类型分类
- **状态切换**：活跃↔历史

### 3. 复盘便签
- **指数复盘**：主要指数表现分析
- **市场分析**：板块轮动、资金流向
- **策略笔记**：成功经验、失败教训
- **明日计划**：操作计划和风险提示

### 4. 统计分析
- **交易分析**：交易次数、金额统计
- **观察池分析**：观察池表现分析
- **可视化图表**：交易数据图表展示
- **综合报告**：生成详细分析报告

### 5. 系统设置
- **文件管理**：目录结构和文件管理
- **数据维护**：数据库备份和清理
- **系统配置**：配置参数调整
- **关于系统**：版本信息和依赖检查

## 🔧 设计模式

### 面向对象的页面设计
系统采用面向对象的设计模式：

1. **BasePage基类**
   - 定义页面通用接口
   - 提供数据获取方法
   - 管理页面生命周期

2. **页面子类**
   - 每个功能页面独立类
   - 继承BasePage实现具体功能
   - 页面之间低耦合

3. **页面工厂模式**
   - 根据用户选择创建页面实例
   - 按需加载，减少内存占用
   - 页面实例使用后销毁

### 优点
- **模块化**：每个页面独立，易于维护
- **可扩展**：新增页面只需创建新类
- **高性能**：按需加载，资源高效利用
- **标准化**：统一接口，代码规范

## 📊 数据库设计

### 核心表结构

#### trades表（交易记录）
```sql
CREATE TABLE trades (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    trade_date DATE NOT NULL,
    stock_code TEXT NOT NULL,
    stock_name TEXT NOT NULL,
    action TEXT NOT NULL,  -- BUY/SELL
    quantity INTEGER NOT NULL,
    price REAL NOT NULL,
    amount REAL NOT NULL,
    reason TEXT,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

#### watchlist表（观察池）
```sql
CREATE TABLE watchlist (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    stock_code TEXT NOT NULL UNIQUE,
    stock_name TEXT NOT NULL,
    added_date DATE NOT NULL,
    reason TEXT,
    status TEXT DEFAULT 'active',  -- active/historical
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

#### review_notes表（复盘便签）
```sql
CREATE TABLE review_notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    review_date DATE NOT NULL UNIQUE,
    index_review TEXT,
    market_analysis TEXT,
    strategy_notes TEXT,
    tomorrow_plan TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

## 🎨 Web界面特点

### 响应式设计
- 适配不同屏幕尺寸
- 移动端友好
- 自适应布局

### 用户体验
- 直观的导航菜单
- 清晰的标签页设计
- 实时数据更新
- 丰富的可视化图表

### 功能亮点
- 文件拖拽上传
- 数据筛选和排序
- 一键导出报告
- 模板快速生成

## 🔄 工作流程

### 典型使用场景

1. **每日复盘流程**
   ```
   导入当日交易记录 → 添加操作原因 → 
   更新观察池状态 → 填写复盘便签 → 
   生成分析报告
   ```

2. **股票研究流程**
   ```
   发现潜力股 → 添加到观察池 → 
   跟踪分析 → 决定操作 → 
   记录交易 → 更新观察池状态
   ```

3. **月度总结流程**
   ```
   导出月度交易数据 → 统计分析 → 
   评估观察池表现 → 总结复盘经验 → 
   制定下月计划
   ```

## 🛠️ 维护和扩展

### 数据备份
```bash
# 命令行备份
python cli.py backup

# 或通过Web界面备份
# 进入系统设置 → 数据维护 → 立即备份
```

### 系统升级
1. 备份数据库
2. 更新代码
3. 测试功能
4. 恢复数据（如果需要）

### 自定义扩展

#### 添加新页面
1. 在`web/pages/`目录创建新页面类
2. 继承`BasePage`基类
3. 实现`render()`方法
4. 在`web/main.py`中注册页面

#### 修改配置
编辑`config.py`文件：
- 修改目录路径
- 调整导入格式
- 更新观察池分类
- 自定义复盘模板

## 📞 故障排除

### 常见问题

1. **导入文件失败**
   - 检查文件格式
   - 确认列名匹配
   - 查看文件编码

2. **Web应用无法启动**
   - 检查依赖是否安装
   - 确认端口是否被占用
   - 查看错误日志

3. **数据库错误**
   - 检查数据库文件权限
   - 确认表结构正确
   - 尝试数据库备份和恢复

### 获取帮助
1. 查看README文档
2. 运行测试脚本检查系统
3. 查看错误日志
4. 联系技术支持

## 🎉 开始使用

现在你已经了解了股票复盘系统的所有功能，可以开始使用了！

**建议的入门步骤：**
1. 运行`python start.py`启动向导
2. 选择导入示例数据
3. 浏览各个功能页面
4. 导入自己的交易记录
5. 开始日常复盘工作

祝你投资顺利，复盘有成！📈💰