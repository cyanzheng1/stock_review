# 股票复盘系统

一个用于股票交易记录管理、复盘分析和观察池管理的Python系统。

## 功能特点

1. **交易记录管理**
   - 导入从交易系统导出的CSV/Excel/JSON格式交易记录
   - 手动添加单笔交易记录
   - 快速为交易记录添加操作原因

2. **观察池管理**
   - 添加股票到观察池
   - 将清仓股票移到历史观察池
   - 查看活跃和历史观察池

3. **复盘便签**
   - 记录每日指数复盘
   - 市场分析笔记
   - 策略总结和明日计划

4. **全局预览**
   - 交易统计概览
   - 观察池状态
   - 最新复盘记录

5. **报告导出**
   - 导出Excel报告
   - 导出Markdown格式报告
   - 导出JSON数据

## 安装依赖

```bash
pip install pandas sqlite3
# 如果需要Excel支持
pip install openpyxl xlrd
```

## 快速开始

### 1. 交互式模式

运行主程序进入交互式菜单：

```bash
cd stock_review
python main.py
```

### 2. 命令行模式

streamlit run /Users/joyfulzheng/PycharmProjects/stock_review/app.py


```bash
# 查看帮助
python cli.py --help

# 导入交易记录
python cli.py import trades.csv

# 添加交易记录
python cli.py add-trade --date 2024-01-15 --code 000001 --name 平安银行 --action BUY --quantity 1000 --price 10.50 --reason "技术突破"

# 快速添加操作原因
python cli.py add-reason 1 "突破前期高点"

# 添加到观察池
python cli.py watchlist add --code 000001 --name 平安银行 --reason "银行龙头"

# 添加复盘便签
python cli.py review add --date 2024-01-15 --index "上证指数上涨1.5%" --market "金融板块领涨" --strategy "持有银行股" --plan "关注成交量"

# 查看统计
python cli.py stats

# 导出报告
python cli.py export --output report.xlsx --format excel
python cli.py export --output report.md --format markdown
```

### 3. 生成模板

```bash
# 生成交易记录模板
python cli.py template --type trade --format csv
python cli.py template --type trade --format excel
python cli.py template --type trade --format json

# 生成复盘模板
python cli.py template --type review
```

## 文件结构

```
stock_review/
├── __init__.py          # 包初始化文件
├── main.py              # 主程序（交互式菜单）
├── cli.py               # 命令行界面
├── config.py            # 配置文件
├── utils.py             # 工具函数
├── README.md            # 说明文档
└── stock_review.db      # SQLite数据库（自动创建）

数据目录（自动创建）:
data/                    # 数据存储目录
reports/                 # 报告输出目录
templates/               # 模板文件目录
  ├── trade_templates/   # 交易记录模板
  └── review_template.md # 复盘模板
```

## 数据库结构

### trades 表（交易记录）
- id: 主键
- trade_date: 交易日期
- stock_code: 股票代码
- stock_name: 股票名称
- action: 操作类型（BUY/SELL）
- quantity: 数量
- price: 价格
- amount: 金额（自动计算）
- reason: 操作原因
- notes: 备注
- created_at: 创建时间

### watchlist 表（观察池）
- id: 主键
- stock_code: 股票代码（唯一）
- stock_name: 股票名称
- added_date: 添加日期
- reason: 添加原因
- status: 状态（active/historical）
- notes: 备注
- created_at: 创建时间

### review_notes 表（复盘便签）
- id: 主键
- review_date: 复盘日期（唯一）
- index_review: 指数复盘
- market_analysis: 市场分析
- strategy_notes: 策略笔记
- tomorrow_plan: 明日计划
- created_at: 创建时间

## 交易记录导入格式

系统支持多种格式的交易记录导入：

### CSV格式示例
```csv
日期,股票代码,股票名称,操作,数量,价格,金额,原因,备注
2024-01-15,000001,平安银行,BUY,1000,10.50,10500.00,技术突破,突破前期高点
2024-01-16,600519,贵州茅台,SELL,100,1800.00,180000.00,止盈,达到目标价位
```

### Excel格式
与CSV格式相同，使用相同的列名。

### JSON格式示例
```json
{
  "trades": [
    {
      "trade_date": "2024-01-15",
      "stock_code": "000001",
      "stock_name": "平安银行",
      "action": "BUY",
      "quantity": 1000,
      "price": 10.50,
      "amount": 10500.00,
      "reason": "技术突破",
      "notes": "突破前期高点"
    }
  ]
}
```

## 复盘便签模板

系统提供标准的复盘模板，包含以下部分：

```markdown
# 每日复盘便签

## 指数复盘
- 上证指数: 
- 深证成指: 
- 创业板指: 
- 北向资金: 
- 市场情绪: 

## 市场分析
- 热点板块: 
- 资金流向: 
- 成交量: 
- 技术面: 

## 策略笔记
- 成功操作: 
- 失败教训: 
- 改进点: 

## 明日计划
- 重点关注: 
- 操作计划: 
- 风险提示: 
```

## 使用示例

### 示例1：完整的工作流程

```bash
# 1. 生成模板
python cli.py template --type trade --format csv

# 2. 编辑模板文件 templates/trade_templates/trade_template.csv
#    添加你的交易记录

# 3. 导入交易记录
python cli.py import templates/trade_templates/trade_template.csv

# 4. 添加观察池
python cli.py watchlist add --code 000001 --name 平安银行 --reason "银行龙头"

# 5. 添加复盘
python cli.py review add --date 2024-01-15 \
  --index "上证指数上涨1.5%，创业板指下跌0.5%" \
  --market "金融板块领涨，科技股调整" \
  --strategy "持有银行股，减仓科技股" \
  --plan "关注成交量变化，控制仓位"

# 6. 查看全局预览
python cli.py stats

# 7. 导出报告
python cli.py export --output 我的复盘报告.xlsx
```

### 示例2：批量操作

```bash
# 批量添加交易记录
python cli.py add-trade --date 2024-01-15 --code 000001 --name 平安银行 --action BUY --quantity 1000 --price 10.50
python cli.py add-trade --date 2024-01-15 --code 600036 --name 招商银行 --action BUY --quantity 500 --price 32.80
python cli.py add-trade --date 2024-01-16 --code 000001 --name 平安银行 --action SELL --quantity 500 --price 11.20 --reason "部分止盈"

# 批量添加到观察池
python cli.py watchlist add --code 000001 --name 平安银行 --reason "银行龙头"
python cli.py watchlist add --code 600036 --name 招商银行 --reason "零售银行"
python cli.py watchlist add --code 600519 --name 贵州茅台 --reason "白酒龙头"

# 将已清仓股票移到历史观察池
python cli.py watchlist historical --code 000001
```

## 高级功能

### 自定义配置
编辑 `config.py` 文件可以自定义：
- 数据存储路径
- 交易记录导入格式
- 观察池分类
- 复盘模板

### 数据备份
```bash
# 备份数据库
python cli.py backup
# 备份文件保存在 backups/ 目录
```

### 数据分析
使用 `utils.py` 中的工具函数进行数据分析：
- 计算交易统计
- 分析观察池表现
- 生成交易摘要

## 注意事项

1. 首次运行会自动创建数据库和目录结构
2. 股票代码支持A股（6位）、港股（5位）、美股（1-5位字母）
3. 日期格式支持多种格式，建议使用 YYYY-MM-DD
4. 观察池中的股票代码是唯一的，重复添加会更新记录
5. 复盘便签的日期是唯一的，同一天只能有一条记录

## 后续开发计划

- [ ] Web界面（Streamlit）
- [ ] 图表可视化
- [ ] 交易策略回测
- [ ] 与实时行情集成
- [ ] 移动端应用

## 贡献

欢迎提交Issue和Pull Request来改进这个系统。
