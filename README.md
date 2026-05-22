# Sales Copilot

Sales Copilot 是一个面向中小商家、电商运营和初级数据分析用户的销售数据分析 MVP。用户上传销售 CSV 或 Excel 文件后，系统会自动预览数据、识别关键字段、统计核心指标、生成图表，并调用 DeepSeek 输出中文销售洞察。

## 1. 项目简介

这个项目聚焦一个最小可用闭环：

上传销售文件 → 预览数据 → 自动识别字段 → 统计指标 → 生成图表 → 输出 AI 销售洞察

项目基于 Streamlit 单体实现，适合在 Mac 本地快速运行，也便于初学者继续迭代。

## 2. 功能说明

- 支持上传 `.csv` 和 `.xlsx` 销售文件
- 自动识别订单 ID、日期、地区、销售额、品类字段
- 支持中英文常见字段名兼容
- 自动完成基础清洗、空值处理、日期转换和错误提示
- 展示前 10 行数据预览
- 展示核心指标：
  - 总销售额
  - 订单数
  - 记录数
- 生成 2 张 Plotly 图表：
  - 销售趋势
  - 地区销售分布
- 通过 OpenAI 兼容接口调用 DeepSeek 生成中文销售洞察
- 当未配置 API Key 时，页面不会报错，会给出友好提示

## 3. 技术栈

- Python 3.10+
- Streamlit
- Pandas
- Plotly
- OpenAI Python SDK
- DeepSeek（OpenAI 兼容接口）
- python-dotenv

## 4. 安装步骤（Mac）

先进入项目目录：

```bash
cd sales-copilot
```

确认本机 Python 版本：

```bash
python3 --version
```

建议使用 Python 3.10 及以上版本。

## 5. 创建虚拟环境

```bash
python3 -m venv venv
source venv/bin/activate
```

激活后，终端前面通常会出现 `(venv)`。

## 6. 安装依赖

```bash
pip install -r requirements.txt
```

## 7. 配置 `.env`

复制示例配置：

```bash
cp .env.example .env
```

然后编辑 `.env` 文件，填入你的 DeepSeek 配置：

```env
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
```

说明：

- `DEEPSEEK_API_KEY`：你的 DeepSeek API Key
- `DEEPSEEK_BASE_URL`：DeepSeek OpenAI 兼容接口地址
- `DEEPSEEK_MODEL`：默认示例为 `deepseek-chat`

如果你暂时没有配置 API Key，应用依然可以运行，只是不会生成 AI 洞察。

## 8. 启动命令

```bash
streamlit run app.py
```

启动成功后，浏览器会自动打开本地页面；如果没有自动打开，可以复制终端里给出的本地地址到浏览器访问。

## 9. 示例数据说明

项目自带示例文件：

- [sample_data/sample_sales.csv](sample_data/sample_sales.csv)

字段包括：

- `order_id`
- `order_date`
- `region`
- `sales_amount`
- `category`

示例数据共 18 行，可以直接用于体验完整流程，包括图表和 AI 洞察。

## 10. 项目结构

```text
sales-copilot/
├── app.py
├── requirements.txt
├── README.md
├── .env.example
├── sample_data/
│   └── sample_sales.csv
└── utils/
    ├── __init__.py
    ├── file_parser.py
    ├── field_mapper.py
    ├── analyzer.py
    ├── charts.py
    └── llm_report.py
```

## 11. 常见问题

### 1）为什么上传后无法开始分析？

最常见原因是缺少关键字段。当前版本要求必须识别出以下字段：

- 日期字段
- 地区字段
- 销售额字段

如果字段名不在内置候选范围内，页面会提示你缺少哪些字段。

### 2）为什么没有生成 AI 洞察？

可能原因：

- 没有配置 `.env`
- `DEEPSEEK_API_KEY` 未填写
- `DEEPSEEK_BASE_URL` 不正确
- 当前网络无法访问模型接口

即使 AI 洞察失败，图表和核心指标仍然可以正常查看。

### 3）为什么订单数和记录数一样？

如果上传数据中没有识别到订单 ID 字段，系统会按记录数作为订单数估算。这一逻辑已经在代码中做了注释，方便后续继续扩展。

### 4）支持哪些文件格式？

当前仅支持：

- `.csv`
- `.xlsx`

### 5）为什么日期没有成功识别？

请尽量确保日期列内容可以被 Pandas 正常转换，例如：

- `2026-03-01`
- `2026/03/01`
- `2026-03-01 10:30:00`

如果日期列内容格式混乱，清洗后可能没有可分析数据。

## 12. 后续可扩展方向

本项目当前只实现 MVP，不包含登录、历史记录、多文件对比、导出 PDF、异常检测等功能。后续你可以在此基础上继续扩展：

- 新增更多图表
- 支持筛选器
- 增加品类分析面板
- 增加报告导出
- 增加多文件分析

## 13. 工程假设

- 默认面向 Mac 本地开发环境
- 默认使用单体 Streamlit 应用
- 默认销售额字段可转换为数值
- 默认日期字段可被 Pandas 转成日期
- AI 报告只发送结构化摘要，不发送完整原始表，满足 MVP 的成本和隐私控制要求
