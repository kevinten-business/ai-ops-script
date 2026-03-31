# AI Ops Script

<p align="center">
  <img src="docs/images/hero-banner.png" alt="AI Ops Script - 智能化运维脚本体系" width="800"/>
</p>

<p align="center">
  <strong>智能化运维脚本体系</strong> — 企业级 AIOps 自动化运维框架
</p>

<p align="center">
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/python-3.9%2B-blue.svg" alt="Python 3.9+"/></a>
  <a href="#testing"><img src="https://img.shields.io/badge/tests-89%20passed-brightgreen.svg" alt="Tests"/></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green.svg" alt="License"/></a>
</p>

通过统一的脚本框架和 AI 增强技术，实现从传统人工运维到智能化自动化的转变。支持多团队并行分析、LLM 根因分析、分级通知路由和自动报告生成。

---

## 系统架构

```mermaid
graph TD
    subgraph 用户触发层
        CLI["CLI 命令行"]
        API["API 调用"]
    end

    subgraph 脚本调度层
        REG["脚本注册中心"]
        BASE["Script 抽象基类"]
    end

    subgraph 业务脚本层
        ERR["错误分析脚本"]
        ALT["告警分析脚本"]
        LOG["日志扫描脚本"]
        TRC["日志追踪脚本"]
        PRD["任务预测脚本"]
        UTL["辅助工具脚本"]
    end

    subgraph 数据处理层
        EXE["并行执行引擎<br/>ThreadPoolExecutor"]
        LLM["LLM 分析引擎"]
        CFG["配置驱动系统"]
    end

    subgraph 输出执行层
        NTF["分级通知路由"]
        RPT["报告生成器"]
    end

    CLI --> REG
    API --> REG
    REG --> BASE
    BASE --> ERR & ALT & LOG & TRC & PRD & UTL
    ERR & ALT & LOG & TRC & PRD --> EXE
    ERR & ALT & TRC --> LLM
    ERR & ALT & LOG & TRC & PRD & UTL --> CFG
    ERR & ALT & LOG & TRC & PRD --> NTF
    ERR & ALT & LOG & TRC & PRD & UTL --> RPT

    style CLI fill:#4A90D9,color:#fff
    style API fill:#4A90D9,color:#fff
    style BASE fill:#F5A623,color:#fff
    style EXE fill:#7B68EE,color:#fff
    style LLM fill:#7B68EE,color:#fff
    style NTF fill:#D0021B,color:#fff
    style RPT fill:#417505,color:#fff
```

<p align="center">
  <img src="docs/images/architecture-overview.png" alt="多团队 AI 分析与分级通知架构" width="600"/>
  <br/>
  <em>多团队数据汇聚 → AI 智能分析 → 分级通知路由</em>
</p>

## 核心设计：渐进式执行架构

```mermaid
graph LR
    subgraph "第一层：统一抽象接口"
        A["Script ABC<br/><i>execute() + script_name()</i>"]
    end

    subgraph "第二层：业务逻辑实现"
        B1["AppErrorDayScript"]
        B2["BigEyesTeamAnalyser"]
        B3["LogScannerScript"]
        B4["LogTracerScript"]
        B5["TaskPredictorScript"]
        B6["TimeUtilScript"]
    end

    subgraph "第三层：扩展功能组件"
        C1["ParallelExecutor"]
        C2["LLMClient"]
        C3["NotificationRouter"]
        C4["ReportGenerator"]
        C5["KnowledgeBase"]
    end

    A --> B1 & B2 & B3 & B4 & B5 & B6
    B1 & B2 -.-> C1
    B1 & B2 & B4 -.-> C2
    B1 -.-> C3
    B4 -.-> C5
    B1 & B2 & B3 & B4 & B5 & B6 -.-> C4

    style A fill:#F5A623,color:#fff
    style C1 fill:#7B68EE,color:#fff
    style C2 fill:#7B68EE,color:#fff
    style C3 fill:#D0021B,color:#fff
    style C4 fill:#417505,color:#fff
    style C5 fill:#7B68EE,color:#fff
```

## 脚本执行生命周期

每个脚本通过 `run()` 方法触发完整的生命周期管理：

```mermaid
sequenceDiagram
    participant User as 调用方
    participant Script as Script.run()
    participant Before as before_execute()
    participant Execute as execute()
    participant After as after_execute()

    User->>Script: run(params)
    Script->>Script: 记录开始时间
    Script->>Script: 日志: Starting script

    Script->>Before: before_execute(params)
    Before-->>Script: 初始化完成

    Script->>Execute: execute(params)

    alt 执行成功
        Execute-->>Script: ScriptResult(success=True)
        Script->>After: after_execute(result)
        After-->>Script: 清理完成
        Script->>Script: 记录耗时
        Script-->>User: ScriptResult ✅
    else 执行异常
        Execute--xScript: Exception
        Script->>Script: 日志: Script failed
        Script-->>User: ScriptResult(success=False) ❌
    end
```

## 分级通知路由

根据问题严重程度智能路由到不同通知渠道：

```mermaid
flowchart LR
    Issue["检测到问题"]

    Issue --> Check{"严重程度?"}

    Check -->|"NORMAL 🟢"| N1["默认通知渠道<br/>通知应用负责人"]
    Check -->|"HIGH 🟡"| N2["团队群聊<br/>集体协作处理"]
    Check -->|"ULTRA_HIGH 🔴"| N3["管理层通道<br/>紧急升级介入"]

    N1 --> Log["记录通知日志"]
    N2 --> Log
    N3 --> Log

    style Check fill:#F5A623,color:#fff
    style N1 fill:#417505,color:#fff
    style N2 fill:#F5A623,color:#000
    style N3 fill:#D0021B,color:#fff
```

## 多团队并行执行流程

`AppErrorMgTeamScript` 展示了多团队隔离并行分析能力：

```mermaid
flowchart TB
    Start["加载团队配置"] --> Fork

    Fork["ParallelExecutor<br/>ThreadPoolExecutor"]

    Fork --> T1["Team Alpha<br/>错误数据采集 → 问题检测"]
    Fork --> T2["Team Beta<br/>错误数据采集 → 问题检测"]
    Fork --> T3["Team N...<br/>错误数据采集 → 问题检测"]

    T1 --> Merge["汇聚结果"]
    T2 --> Merge
    T3 --> Merge

    Merge --> LLM["LLM 根因分析<br/><i>高优问题深度分析</i>"]
    LLM --> Notify["智能通知分发<br/><i>按团队隔离路由</i>"]
    Notify --> Report["生成综合报告"]

    style Fork fill:#7B68EE,color:#fff
    style LLM fill:#4A90D9,color:#fff
    style Notify fill:#D0021B,color:#fff
    style Report fill:#417505,color:#fff
```

## 类关系图

```mermaid
classDiagram
    class Script {
        <<abstract>>
        +run(params) ScriptResult
        +execute(params)* ScriptResult
        +script_name()* str
        +before_execute(params)
        +after_execute(result)
    }

    class AppErrorDayScript {
        +collect_error_data()
        +detect_issues()
        +perform_llm_analysis()
    }

    class AppErrorMgTeamScript {
        +load_team_configs()
        -_analyze_team()
    }

    class BigEyesTeamAnalyser {
        +analyze_trends()
        +detect_anomalies()
        +generate_ai_insights()
    }

    class LogScannerScript {
        +scan_logs()
        +check_thresholds()
    }

    class LogTracerScript {
        +correlate_events()
        +search_knowledge()
        +analyze_with_rag()
    }

    class TaskPredictorScript {
        +analyze_execution_trends()
        +generate_predictions()
        +identify_risks()
    }

    class ParallelExecutor {
        +execute(tasks, task_fn) List~TaskResult~
    }

    class LLMClient {
        <<abstract>>
        +analyze(prompt)* AnalysisResult
        +build_prompt(data, context) str
    }

    class NotificationRouter {
        +route(issue, team) NotificationRecord
        +route_batch(issues, team)
    }

    class ReportGenerator {
        +generate(results) str
    }

    Script <|-- AppErrorDayScript
    AppErrorDayScript <|-- AppErrorMgTeamScript
    Script <|-- BigEyesTeamAnalyser
    Script <|-- LogScannerScript
    Script <|-- LogTracerScript
    Script <|-- TaskPredictorScript

    AppErrorMgTeamScript --> ParallelExecutor
    AppErrorDayScript --> LLMClient
    AppErrorDayScript --> NotificationRouter
    BigEyesTeamAnalyser --> LLMClient
    LogTracerScript --> LLMClient
```

## 项目结构

```
ai-ops-script/
├── config/
│   ├── teams.json              # 多团队配置 (团队名/群组/Bot Token)
│   └── settings.json           # 全局设置 (LLM/执行器/通知/日志)
├── src/
│   ├── base.py                 # Script 抽象基类 (生命周期管理)
│   ├── models.py               # 数据模型 (Severity/Issue/ScriptResult/...)
│   ├── config.py               # 配置加载器 (JSON + 环境变量覆盖)
│   ├── executor.py             # 并行执行引擎 (ThreadPoolExecutor)
│   ├── llm_client.py           # LLM 客户端抽象 (Strategy 模式)
│   ├── notification.py         # 三级通知路由 (普通/高优/极高优)
│   ├── report.py               # Markdown 报告生成器
│   ├── main.py                 # CLI 入口
│   └── scripts/
│       ├── error_analysis.py   # 多团队错误分析 (并行 + LLM)
│       ├── alert_analysis.py   # 告警趋势分析 (异常检测)
│       ├── log_scanner.py      # 日志扫描 (阈值告警)
│       ├── log_tracer.py       # 日志追踪 (RAG 知识增强)
│       ├── task_predictor.py   # 任务预测 (趋势分析)
│       └── utils_script.py     # 工具脚本 (时间处理/配置检查)
└── tests/                      # 89 个单元测试
    ├── conftest.py
    ├── test_base.py
    ├── test_models.py
    ├── test_config.py
    ├── test_executor.py
    ├── test_llm_client.py
    ├── test_notification.py
    ├── test_report.py
    └── test_scripts/
        ├── test_error_analysis.py
        ├── test_alert_analysis.py
        ├── test_log_scanner.py
        ├── test_log_tracer.py
        ├── test_task_predictor.py
        └── test_utils_script.py
```

## 快速开始

### 环境要求

- Python 3.9+
- pytest 7.0+ (开发依赖)

### 安装

```bash
git clone https://github.com/kevinten-ai/ai-ops-script.git
cd ai-ops-script
pip install -e ".[dev]"
```

### CLI 使用

```bash
# 查看所有可用脚本
python -m src.main list

# 运行脚本
python -m src.main run log_scanner
python -m src.main run alert_analysis
python -m src.main run error_day --params '{"enable_llm": true}'

# 生成 Markdown 报告
python -m src.main run alert_analysis --report

# 详细日志模式
python -m src.main run error_mg_team -v
```

### 输出示例

```
$ python -m src.main run log_scanner

Script: log_scanner
Status: SUCCESS
Summary: Scanned application: 3 patterns matched, 2 threshold violations
Issues: 2
  [normal] Warning rate threshold exceeded: 25.0%
  [ultra_high] FATAL logs detected: 3 occurrences
```

```
$ python -m src.main run alert_analysis --report

# Operations Report

**Scripts Executed:** 1

## Summary
| Script | Status | Issues | High+ Issues |
|--------|--------|--------|-------------|
| bigeyes_team_analyser | ✅ Pass | 2 | 2 |

### Issues
1. 🟡 **Anomaly: CPU_High trending increasing** [high]
2. 🔴 **Anomaly: API_Latency trending increasing** [ultra_high]

### AI Analysis
**Root Cause:** ...
**Confidence:** 75%
```

### 编程接口

```python
from src.scripts.error_analysis import AppErrorMgTeamScript
from src.config import ConfigLoader
from src.llm_client import MockLLMClient

script = AppErrorMgTeamScript(
    config_loader=ConfigLoader("config"),
    llm_client=MockLLMClient(),
)
result = script.run({"enable_llm": True, "time_range": "3days"})

print(result.success)       # True
print(len(result.issues))   # 问题数量
print(result.analysis)      # LLM 分析结果
```

## 配置说明

### 团队配置 (`config/teams.json`)

```json
{
  "teams": [
    {
      "teamName": "TeamAlpha",
      "teamConfig": "team_alpha_apps.json",
      "teamGroup": "group_alpha",
      "teamHighBot": "bot_token_alpha",
      "teamParentId": "parent_alpha"
    }
  ]
}
```

### 全局设置 (`config/settings.json`)

```json
{
  "llm": { "enabled": true, "model": "gpt-4", "max_tokens": 2000 },
  "executor": { "max_workers": 4, "timeout_seconds": 300 },
  "notification": { "enabled": true, "default_channel": "ops-alerts" }
}
```

### 环境变量覆盖

使用 `AIOPS_` 前缀 + 双下划线分隔覆盖任意配置项：

```bash
export AIOPS_LLM__ENABLED=false
export AIOPS_EXECUTOR__MAX_WORKERS=8
```

<p align="center">
  <img src="docs/images/dashboard-analytics.png" alt="运维分析仪表盘" width="600"/>
  <br/>
  <em>错误趋势分析 · 团队性能指标 · 系统健康度 · 告警卡片</em>
</p>

## 脚本清单

| 脚本 | 类名 | 功能 |
|------|------|------|
| `error_day` | `AppErrorDayScript` | 单团队每日错误分析 |
| `error_mg_team` | `AppErrorMgTeamScript` | 多团队并行错误分析 + 通知路由 |
| `alert_analysis` | `BigEyesTeamAnalyser` | 告警趋势分析 + 异常检测 |
| `log_scanner` | `LogScannerScript` | 日志模式扫描 + 阈值告警 |
| `log_tracer` | `LogTracerScript` | 日志链路追踪 + RAG 知识增强 |
| `task_predictor` | `TaskPredictorScript` | 任务执行趋势预测 |
| `time_util` | `TimeUtilScript` | 时间窗口计算工具 |
| `config_check` | `ConfigCheckScript` | 配置完整性校验 |

## Testing

```bash
# 运行全部测试
python -m pytest tests/ -v

# 运行特定模块
python -m pytest tests/test_scripts/test_error_analysis.py -v

# 查看测试覆盖
python -m pytest tests/ --tb=short -q
```

```
89 passed in 0.2s
```

## 设计原则

| 原则 | 实现方式 |
|------|----------|
| **单一职责** | 每个脚本专注一个运维场景 |
| **开闭原则** | 新增脚本只需继承 `Script`，无需修改框架 |
| **依赖倒置** | 通过 `LLMClient` 抽象接口解耦 AI 分析实现 |
| **配置驱动** | JSON 配置 + 环境变量覆盖，零代码调整行为 |
| **故障隔离** | `ParallelExecutor` 中每个任务独立，互不影响 |

## 扩展指南

### 添加新脚本

```python
from src.base import Script
from src.models import ScriptResult

class MyCustomScript(Script):
    def script_name(self) -> str:
        return "my_custom_script"

    def execute(self, params=None) -> ScriptResult:
        # 你的业务逻辑
        return ScriptResult(
            script_name=self.script_name(),
            success=True,
            summary="Done",
        )
```

然后在 `src/main.py` 的 `build_registry()` 中注册即可。

### 接入真实 LLM

实现 `LLMClient` 接口：

```python
from src.llm_client import LLMClient
from src.models import AnalysisResult

class OpenAIClient(LLMClient):
    def analyze(self, prompt, context=None) -> AnalysisResult:
        response = openai.chat.completions.create(...)
        return AnalysisResult(
            root_cause=response.root_cause,
            impact_assessment=response.impact,
            recommendations=response.solutions,
            confidence_score=response.confidence,
        )
```

---

*基于 [智能化运维脚本体系总结](智能化运维脚本体系总结.md) 设计文档实现。*
