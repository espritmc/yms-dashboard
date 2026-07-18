# YMS Dashboard

半导体良率管理与工程分析原型系统（Yield Management System）。

- 当前版本：`v2.0.0`
- 运行方式：Streamlit + FastAPI + SQLite
- 适用场景：本地演示、工程分析学习、功能原型验证

> 本项目目前是可运行的工程原型，不是已经接入晶圆厂生产环境的商业 YMS。仓库内的演示数据均为合成数据。

## 项目简介

YMS Dashboard 将 Lot、工艺测量、设备 Recipe、缺陷和良率数据组织在同一个本地系统中，用于完成以下工程任务：

- 查看 Lot、Measurement、Defect 等关键数据概况；
- 使用 SPC 控制图识别过程异常和趋势；
- 使用 Wafer Map 和 Pareto 分析观察缺陷分布；
- 分析工艺参数与良率之间的 Pearson/Spearman 相关性；
- 进行 DOE、MSA/GR&R 和良率损失分析；
- 导入并查看产品 Runcard / Process Flow；
- 通过 REST API 查询数据和调用分析功能。

系统的核心价值不是直接给出根因，而是帮助工程师从大量制造数据中缩小调查范围，再结合设备履历、Recipe、工艺变更和工程实验验证原因。

## 系统架构

```mermaid
flowchart LR
    A["CSV / Excel / Runcard"] --> B["Streamlit Dashboard"]
    B --> C["SQLite: yms_data.db"]
    D["FastAPI REST API"] <--> C
    C --> E["Analysis Engines"]
    E --> F["SPC / Correlation / GR&R / Yield / Wafer Map"]
    F --> B
```

| 层级 | 实现 | 说明 |
|---|---|---|
| 用户界面 | Streamlit | 11 个分析与数据管理页面 |
| API | FastAPI | 数据查询、上传及分析接口 |
| 数据库 | SQLite | 本地单文件数据库，首次启动自动创建和升级 |
| 数据处理 | Pandas / NumPy / SciPy | 清洗、聚合和统计计算 |
| 可视化 | Plotly / Matplotlib | 控制图、趋势图、热力图和 Wafer Map |
| 分析模块 | `src/yms/analysis/` | SPC、相关性、MSA/GR&R、良率分析 |

## 功能页面

| 页面 | 主要功能 |
|---|---|
| Dashboard | Lot、测量、缺陷和受影响批次 KPI；缺陷 Pareto；参数趋势 |
| Data Upload | 上传 CSV/Excel、下载模板、手工录入数据 |
| Data Query | 表数据浏览、筛选和只读 SQL 查询 |
| SPC Analysis | 控制限、过程能力、报警规则和分布分析 |
| Wafer Map | 按晶圆、缺陷类型和严重程度查看空间分布 |
| Lot Gantt | 按测量时间生成 Lot 工艺步骤时间轴 |
| DOE | 试验设计、主效应、交互作用、模型拟合和残差诊断 |
| MSA/GR&R | ANOVA / Xbar-R 方法、重复性、再现性和 ndc 分析 |
| Correlation | Pearson/Spearman 热力图、参数排名和散点图 |
| Yield Analysis | 缺陷 Pareto、良率损失、缺陷密度和 Kill Ratio 估算 |
| Process Flow | 解析 Excel Runcard 并导入工艺流程 |

## 快速开始

### 环境要求

- Python 3.9 或以上；本地验证环境为 Python 3.12；
- macOS、Linux 或 Windows；
- 约 1 GB 可用空间用于 Python 环境和依赖；
- 无需单独安装数据库。

### macOS / Linux

```bash
git clone https://github.com/Erwinbo/yms-dashboard.git
cd yms-dashboard

python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

首次学习可以生成一套合成数据：

```bash
.venv/bin/python scripts/regenerate_mock_data.py
```

> `regenerate_mock_data.py` 会清空当前 SQLite 中的 Lots、Measurements、Defects、DOE 和 GR&R 演示表。只应在空数据库或确认可以覆盖的演示环境中运行。

启动网页：

```bash
./start_dashboard.sh
```

浏览器访问：<http://127.0.0.1:8501>

### Windows

```powershell
git clone https://github.com/Erwinbo/yms-dashboard.git
cd yms-dashboard

py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python scripts\regenerate_mock_data.py
.venv\Scripts\python -m streamlit run app\main.py
```

### 不加载演示数据

可以直接启动 Dashboard。系统会自动创建空的 `app/yms_data.db`，然后通过 Data Upload 页面导入自己的数据。

## 启动 REST API

macOS / Linux：

```bash
./start_api.sh
```

Windows：

```powershell
cd app
..\.venv\Scripts\python api.py
```

| 地址 | 用途 |
|---|---|
| <http://127.0.0.1:8000/api/health> | 健康检查 |
| <http://127.0.0.1:8000/docs> | Swagger API 文档 |
| <http://127.0.0.1:8000/redoc> | ReDoc API 文档 |

## 数据模型

网页系统实际使用 `app/yms_data.db`。主要数据表如下：

| 表 | 用途 | 关键字段 |
|---|---|---|
| `Lots` | 批次和良率 | `Lot_ID`, `Product_ID`, `Start_Time`, `End_Time`, `Status`, `Yield` |
| `Measurements` | 工艺与设备测量 | `Lot_ID`, `Timestamp`, `Parameter_Name`, `Value`, `Recipe` |
| `Defects` | 缺陷记录 | `Lot_ID`, `Wafer_ID`, `Defect_Type`, `Count`, `Severity`, `Timestamp` |
| `DOE_Experiments` | DOE 项目和数据 | `Experiment_Name`, `Factor_1`, `Factor_2`, `Response_Variable`, `Data_JSON` |
| `GRR_Studies` | GR&R 研究定义 | `Study_Name`, `Method`, `Gauge_Name`, `USL`, `LSL`, `Tolerance` |
| `GRR_Measurements` | GR&R 测量明细 | `Study_ID`, `Part_ID`, `Operator_ID`, `Trial`, `Value` |
| `Process_Flow` | Runcard 工艺步骤 | 导入 Process Flow 时自动创建 |

`schema/defect_module.sql` 是更完整的缺陷数据模型参考，并不是当前 Streamlit 网页运行时所使用的数据库。

## 数据导入格式

### Lots

```csv
Lot_ID,Product_ID,Start_Time,End_Time,Status,Yield
LOT-001,DEVICE-A,2026-05-01T08:00:00,2026-05-02T08:00:00,Completed,0.935
```

`Yield` 必须使用 `0–1` 小数：`0.935` 表示 93.5%。不要填写 `93.5`。

### Measurements

```csv
Lot_ID,Timestamp,Parameter_Name,Value,Recipe
LOT-001,2026-05-01T08:00:00,CD_nm,45.2,ETCH_001
```

推荐使用长表格式：每一行表示一个 Lot 在一个时间点的一项参数测量。

### Defects

```csv
Lot_ID,Wafer_ID,Defect_Type,Count,Severity,Timestamp
LOT-001,W01,Particle,5,Major,2026-05-01T10:30:00
```

上传页面会根据字段名自动判断目标数据表。建议先下载系统提供的模板，再填入数据。

## 相关性分析说明

数据库相关性分析需要：

1. 至少 3 个 Lot；
2. 每个 Lot 同时具有 Measurement 和真实 Yield；
3. 至少一个数值型工艺参数；
4. Yield 使用 0–1 小数。

系统不会再为缺失良率自动填入固定值。缺少真实 Yield 时，页面会提示先补充数据。

- Pearson：适合评估近似线性关系；
- Spearman：基于排序，对异常值和非线性单调关系更稳健；
- 相关系数只能作为调查线索，不能单独证明因果关系。

## 演示数据

`scripts/regenerate_mock_data.py` 当前生成：

- 20 个 Lot，其中 16 个 Completed Lot 带 Yield；
- 6 类工艺参数、每个参数 10 次测量，共 960 条 Measurement；
- 9 类合成缺陷数据；
- 可用于 Dashboard、SPC、Lot Gantt、Correlation 和 Yield Analysis 演示。

所有演示数据均为程序生成，不代表真实晶圆厂、客户或产品数据。

## 测试

运行测试：

```bash
.venv/bin/python -m pytest
```

当前集成测试覆盖：

- 旧 SQLite 数据库无损增加 `Lots.Yield` 字段；
- Lots CSV 导入和 Yield 范围校验；
- Measurement 导入；
- 使用真实 Yield 执行相关性分析。

本地修复版本还完成了 11 个 Streamlit 页面、相关性按钮、良率分析按钮、API 健康检查和相关性接口的冒烟验证。

> 当前自动化测试主要覆盖本次集成修复，尚未覆盖所有 SPC、DOE、GR&R 和可视化分支。对生产级用途而言，测试覆盖仍然不足。

## 项目结构

```text
yms-dashboard/
├── app/
│   ├── main.py                       # Streamlit 入口与页面路由
│   ├── api.py                        # FastAPI REST API
│   ├── database.py                   # SQLite 建表、迁移和查询
│   ├── modules/                      # Dashboard、上传、查询、SPC 等页面
│   ├── yms_correlation.py            # 相关性页面
│   ├── yms_doe_enhanced.py           # DOE 页面
│   ├── yms_msa.py                    # MSA/GR&R 页面
│   ├── yms_process_flow.py           # Runcard / Process Flow 页面
│   └── yms_yield.py                  # 良率分析页面
├── src/yms/
│   ├── analysis/
│   │   ├── correlation_engine.py
│   │   ├── correlation_analysis.py
│   │   ├── spc_control_charts.py
│   │   ├── msa_gauge_rr.py
│   │   └── yield_analysis.py
│   └── visualization/
│       └── wafer_map_viz.py
├── scripts/                           # 演示数据与独立分析脚本
├── tests/                             # 集成测试
├── templates/                         # Runcard 模板
├── data/                              # Runcard 示例和上传数据目录
├── docs/                              # 学习资料、工艺笔记和案例
├── knowledge/                         # 半导体术语知识库
├── start_dashboard.sh                 # Streamlit 启动脚本
├── start_api.sh                       # FastAPI 启动脚本
└── requirements.txt
```

## 适用边界与已知限制

当前适合：

- 半导体良率、SPC、DOE、GR&R 和缺陷分析学习；
- 本地功能演示和业务流程验证；
- 使用合成或脱敏数据进行分析方法试验；
- CE、工艺、设备和质量团队的跨职能交流原型。

当前不包含：

- MES、EAP、FDC、APC 或 SECS/GEM 实时连接；
- 企业级身份认证、RBAC、审计日志和权限隔离；
- 多用户并发与高可用数据库；
- 经过晶圆厂生产数据验证的算法精度和性能承诺；
- 商业 YMS 所需的完整部署、监控、备份和灾难恢复能力。

因此，请勿将本仓库描述为已经上线的生产系统。若用于真实制造数据，应先完成安全评审、数据脱敏、验证方案和权限设计。

## 开发与贡献

建议流程：

1. 从 `main` 创建功能或修复分支；
2. 修改代码并补充相应测试；
3. 运行 `python -m pytest`；
4. 提交 Pull Request，由仓库维护者审核后合并。

请不要提交以下本地文件：

- `.venv/`
- `app/yms_data.db`
- `.coverage` / `htmlcov/`
- 客户数据、晶圆厂数据或其他未授权文件

## 项目来源与许可

- GitHub 仓库：<https://github.com/Erwinbo/yms-dashboard>
- 代码与早期文档中的初始作者标识：`lamber`
- 当前仓库元数据标注为 MIT License；正式对外分发前，建议在仓库根目录补充完整的 `LICENSE` 文件。
