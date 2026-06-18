# 多源数据融合的智慧食堂备餐与膳食管理系统

面向高校食堂场景的智能管理平台，融合课程表、天气、客流、订单和菜品营养等多源数据，实现拥挤预警、需求预测、备餐优化和膳食营养分析。

## 系统功能

| 模块 | 功能 | 核心技术 |
|------|------|----------|
| 总览仪表盘 | KPI 卡片、订单趋势、拥挤度概览、餐段收入分布 | Plotly Gauge / 折线图 / 饼图 |
| 食堂拥挤度 | 实时拥挤度仪表盘、客流趋势、时段热力图 | Gauge 三色预警 / Heatmap |
| 订单与销量分析 | 销售趋势、菜品排行、星期×小时热力图、餐段分布 | 排行柱状图 / 热力图 |
| 天气影响分析 | 温度-订单散点图、天气分组统计、工作日/周末对比 | Pearson 相关 / 分组对比 |
| 学生营养分析 | 个人营养追踪、卡路里分布、专业间对比 | 箱线图 / 直方图 |
| 备餐计划与预测 | 预测 vs 实际散点图、误差趋势、窗口供需差距 | 存储过程调用 |
| 预测分析 | 需求预测、What-if 场景模拟、趋势分解、异常检测 | Holt-Winters / 线性回归 / Z-score |

## 技术栈

- **数据库**: SQL Server 2022 (Docker)
- **前端**: Streamlit 多页面应用
- **图表**: Plotly 交互式可视化
- **分析**: pandas + scipy + scikit-learn + statsmodels
- **数据库连接**: pymssql (TDS 协议直连)

## 环境要求

- Python 3.11+
- Docker Desktop
- macOS / Linux / Windows

## 快速开始

### 1. 启动 SQL Server

```bash
# 首次创建容器
docker run --platform linux/amd64 --name smart-canteen-sqlserver \
  -e "ACCEPT_EULA=Y" \
  -e "MSSQL_SA_PASSWORD=YourStrongPassw0rd!" \
  -e "MSSQL_PID=Developer" \
  -p 1433:1433 \
  -d mcr.microsoft.com/mssql/server:2022-latest

# 已创建过则直接启动
docker start smart-canteen-sqlserver
```

### 2. 初始化数据库

在 SQL 客户端（VS Code MSSQL 插件 / Azure Data Studio）中按顺序执行：

```
sql/01_create_database.sql
sql/02_create_tables.sql
sql/03_insert_sample_data.sql
sql/04_views.sql
sql/05_procedures.sql
sql/06_triggers.sql
sql/07_indexes.sql
sql/08_analysis_queries.sql
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 扩展数据量（可选）

```bash
python data_gen/generate_all.py
```

生成规模：

| 数据表 | 记录数 | 说明 |
|--------|-------:|------|
| student_info | 500 | 4 年级 × 15+ 专业 |
| weather_log | 182 | 2025.10 ~ 2026.03 厦门天气 |
| course_schedule | 35 | 含晚间课程和周六课程 |
| traffic_monitoring | 2,184 | 考虑周末/天气/考试周因素 |
| orders | 5,046 | 幂律分布菜品热度 + 季节偏好 |
| meal_prep_plan | 6,552 | 12 窗口 × 182 天 × 3 餐段 |

### 5. 启动应用

```bash
streamlit run app/main.py
```

浏览器访问 http://localhost:8501

## 项目结构

```
├── sql/                        # SQL 脚本
│   ├── 01_create_database.sql
│   ├── 02_create_tables.sql
│   ├── 03_insert_sample_data.sql
│   ├── 04_views.sql            # 3 个视图
│   ├── 05_procedures.sql       # 存储过程
│   ├── 06_triggers.sql         # 触发器
│   ├── 07_indexes.sql
│   └── 08_analysis_queries.sql
├── app/                        # Streamlit Web 应用
│   ├── main.py                 # 主入口
│   ├── db.py                   # 数据库连接层 (pymssql + 缓存)
│   ├── queries.py              # SQL 查询函数
│   ├── utils.py                # 全局常量和配置
│   ├── pages/                  # 7 个功能页面
│   ├── analytics/              # 分析模块
│   │   ├── timeseries.py       # 移动平均、趋势分解
│   │   ├── correlation.py      # Pearson 相关、分组对比
│   │   ├── forecasting.py      # Holt-Winters、线性回归、What-if
│   │   └── anomaly.py          # Z-score、滚动窗口异常检测
│   └── components/             # 可复用组件
│       ├── charts.py           # Plotly 图表工厂
│       ├── metrics.py          # KPI 卡片
│       └── filters.py          # 侧边栏筛选器
├── data_gen/                   # 数据扩展脚本
│   ├── generate_all.py         # 总调度器
│   ├── gen_students.py
│   ├── gen_weather.py
│   ├── gen_courses.py
│   ├── gen_traffic.py
│   ├── gen_orders.py
│   └── gen_meal_prep.py
├── scripts/                    # 辅助脚本
├── docs/                       # 设计说明文档
├── requirements.txt
└── README.md
```

## 预测算法说明

### Holt-Winters 三次指数平滑

适用于有趋势 + 周期性的数据（如每日销量）。三个分量递推更新：

- **水平 (Level)**: `l_t = α(y_t - s_{t-p}) + (1-α)(l_{t-1} + b_{t-1})`
- **趋势 (Trend)**: `b_t = β(l_t - l_{t-1}) + (1-β)b_{t-1}`
- **季节性 (Seasonal)**: `s_t = γ(y_t - l_t) + (1-γ)s_{t-p}`

预测公式: `y_{t+m} = l_t + b_t * m + s_{t-p+(m mod p)}`

### 线性趋势预测

数据不足时的降级方案，用最小二乘线性回归外推。

### What-if 需求模拟

基于业务规则的因子调整：温度（<15°C +8%, >30°C -8%）、工作日（周末 -40%）、考试周（-15%）。

### 异常检测

14 天滚动窗口 Z-score 方法，|z| > 2 标记为异常。

## 数据库 ER 图

```
canteen_info ──< window_info ──< dish_info
     │               │
     │               └──< meal_prep_plan
     │
     └──< traffic_monitoring
                    │
student_info ──< orders ──< dish_info
     │
     └──< course_schedule

weather_log (独立)
```

## 许可证

本项目为数据库系统课程大作业，仅供学习使用。
