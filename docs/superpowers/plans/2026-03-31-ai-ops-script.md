# AI Ops Script System Implementation Plan

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a production-ready intelligent operations scripting framework with unified Script interface, parallel execution, LLM analysis, tiered notifications, and report generation.

**Architecture:** Abstract `Script` base class with JSON-driven configuration. Concrete scripts (error analysis, alert analysis, log scanner, log tracer, task predictor) use a shared parallel executor (`ThreadPoolExecutor`), LLM client abstraction, and tiered notification router. All output flows through a Markdown report generator.

**Tech Stack:** Python 3.9+, pytest, dataclasses, concurrent.futures, abc, json, logging

---

## File Structure

```
ai-ops-script/
├── pyproject.toml                    # Project metadata and dependencies
├── config/
│   ├── teams.json                    # Multi-team configuration
│   └── settings.json                 # Global settings (LLM, notification, etc.)
├── src/
│   ├── __init__.py
│   ├── base.py                       # Script abstract base class
│   ├── models.py                     # Data models (dataclasses)
│   ├── config.py                     # Configuration loader
│   ├── executor.py                   # Parallel execution engine
│   ├── llm_client.py                 # LLM client abstraction
│   ├── notification.py               # Tiered notification routing
│   ├── report.py                     # Markdown report generator
│   ├── scripts/
│   │   ├── __init__.py
│   │   ├── error_analysis.py         # Multi-team error analysis
│   │   ├── alert_analysis.py         # Alert trend analysis
│   │   ├── log_scanner.py            # Log scanning with thresholds
│   │   ├── log_tracer.py             # Log tracing with RAG
│   │   ├── task_predictor.py         # Task execution prediction
│   │   └── utils_script.py           # Time/config utility scripts
│   └── main.py                       # CLI entry point
└── tests/
    ├── __init__.py
    ├── conftest.py                   # Shared fixtures
    ├── test_base.py
    ├── test_models.py
    ├── test_config.py
    ├── test_executor.py
    ├── test_llm_client.py
    ├── test_notification.py
    ├── test_report.py
    └── test_scripts/
        ├── __init__.py
        ├── test_error_analysis.py
        ├── test_alert_analysis.py
        ├── test_log_scanner.py
        ├── test_log_tracer.py
        ├── test_task_predictor.py
        └── test_utils_script.py
```

---

## Chunk 1: Core Framework

### Task 1: Project Setup

**Files:**
- Create: `pyproject.toml`
- Create: `src/__init__.py`
- Create: `tests/__init__.py`
- Create: `tests/conftest.py`

- [ ] **Step 1: Create pyproject.toml with project metadata and dependencies**
- [ ] **Step 2: Create empty __init__.py files and conftest.py**
- [ ] **Step 3: Verify pytest runs with `python -m pytest --co`**
- [ ] **Step 4: Commit**

### Task 2: Data Models

**Files:**
- Create: `src/models.py`
- Test: `tests/test_models.py`

- [ ] **Step 1: Write failing tests for data models (Severity, TeamConfig, AnalysisResult, ScriptResult, NotificationTarget, Issue)**
- [ ] **Step 2: Run tests to verify they fail**
- [ ] **Step 3: Implement all dataclass models**
- [ ] **Step 4: Run tests to verify they pass**
- [ ] **Step 5: Commit**

### Task 3: Script Base Class

**Files:**
- Create: `src/base.py`
- Test: `tests/test_base.py`

- [ ] **Step 1: Write failing tests for Script ABC (execute, script_name, logging, lifecycle hooks)**
- [ ] **Step 2: Run tests to verify they fail**
- [ ] **Step 3: Implement Script base class with abstract methods and logging**
- [ ] **Step 4: Run tests to verify they pass**
- [ ] **Step 5: Commit**

### Task 4: Configuration System

**Files:**
- Create: `src/config.py`
- Create: `config/teams.json`
- Create: `config/settings.json`
- Test: `tests/test_config.py`

- [ ] **Step 1: Write failing tests for ConfigLoader (load_teams, load_settings, env override)**
- [ ] **Step 2: Run tests to verify they fail**
- [ ] **Step 3: Implement ConfigLoader and create JSON config files**
- [ ] **Step 4: Run tests to verify they pass**
- [ ] **Step 5: Commit**

---

## Chunk 2: Infrastructure Components

### Task 5: Parallel Execution Engine

**Files:**
- Create: `src/executor.py`
- Test: `tests/test_executor.py`

- [ ] **Step 1: Write failing tests for ParallelExecutor (submit_tasks, collect_results, error_isolation)**
- [ ] **Step 2: Run tests to verify they fail**
- [ ] **Step 3: Implement ParallelExecutor with ThreadPoolExecutor**
- [ ] **Step 4: Run tests to verify they pass**
- [ ] **Step 5: Commit**

### Task 6: LLM Client

**Files:**
- Create: `src/llm_client.py`
- Test: `tests/test_llm_client.py`

- [ ] **Step 1: Write failing tests for LLMClient ABC and MockLLMClient**
- [ ] **Step 2: Run tests to verify they fail**
- [ ] **Step 3: Implement LLMClient interface and MockLLMClient for testing**
- [ ] **Step 4: Run tests to verify they pass**
- [ ] **Step 5: Commit**

### Task 7: Notification Router

**Files:**
- Create: `src/notification.py`
- Test: `tests/test_notification.py`

- [ ] **Step 1: Write failing tests for NotificationRouter (route by severity: normal/high/ultra_high)**
- [ ] **Step 2: Run tests to verify they fail**
- [ ] **Step 3: Implement NotificationRouter with tiered routing logic**
- [ ] **Step 4: Run tests to verify they pass**
- [ ] **Step 5: Commit**

### Task 8: Report Generator

**Files:**
- Create: `src/report.py`
- Test: `tests/test_report.py`

- [ ] **Step 1: Write failing tests for ReportGenerator (generate Markdown reports)**
- [ ] **Step 2: Run tests to verify they fail**
- [ ] **Step 3: Implement ReportGenerator**
- [ ] **Step 4: Run tests to verify they pass**
- [ ] **Step 5: Commit**

---

## Chunk 3: Script Implementations

### Task 9: Error Analysis Script

**Files:**
- Create: `src/scripts/__init__.py`
- Create: `tests/test_scripts/__init__.py`
- Create: `src/scripts/error_analysis.py`
- Test: `tests/test_scripts/test_error_analysis.py`

- [ ] **Step 1: Write failing tests for AppErrorDayScript and AppErrorMgTeamScript**
- [ ] **Step 2: Run tests to verify they fail**
- [ ] **Step 3: Implement multi-team error analysis with parallel execution and LLM**
- [ ] **Step 4: Run tests to verify they pass**
- [ ] **Step 5: Commit**

### Task 10: Alert Analysis Script

**Files:**
- Create: `src/scripts/alert_analysis.py`
- Test: `tests/test_scripts/test_alert_analysis.py`

- [ ] **Step 1: Write failing tests for BigEyesTeamAnalyser (trend analysis, anomaly detection)**
- [ ] **Step 2: Run tests to verify they fail**
- [ ] **Step 3: Implement alert trend analysis with AI insights**
- [ ] **Step 4: Run tests to verify they pass**
- [ ] **Step 5: Commit**

### Task 11: Log Scanner Script

**Files:**
- Create: `src/scripts/log_scanner.py`
- Test: `tests/test_scripts/test_log_scanner.py`

- [ ] **Step 1: Write failing tests for LogScannerScript (threshold alerts, pattern matching)**
- [ ] **Step 2: Run tests to verify they fail**
- [ ] **Step 3: Implement log scanning with configurable thresholds**
- [ ] **Step 4: Run tests to verify they pass**
- [ ] **Step 5: Commit**

### Task 12: Log Tracer Script

**Files:**
- Create: `src/scripts/log_tracer.py`
- Test: `tests/test_scripts/test_log_tracer.py`

- [ ] **Step 1: Write failing tests for LogTracerScript (trace correlation, RAG knowledge)**
- [ ] **Step 2: Run tests to verify they fail**
- [ ] **Step 3: Implement log tracing with RAG knowledge integration**
- [ ] **Step 4: Run tests to verify they pass**
- [ ] **Step 5: Commit**

### Task 13: Task Predictor Script

**Files:**
- Create: `src/scripts/task_predictor.py`
- Test: `tests/test_scripts/test_task_predictor.py`

- [ ] **Step 1: Write failing tests for TaskPredictorScript (trend analysis, predictions)**
- [ ] **Step 2: Run tests to verify they fail**
- [ ] **Step 3: Implement task prediction with execution trend analysis**
- [ ] **Step 4: Run tests to verify they pass**
- [ ] **Step 5: Commit**

### Task 14: Utility Scripts

**Files:**
- Create: `src/scripts/utils_script.py`
- Test: `tests/test_scripts/test_utils_script.py`

- [ ] **Step 1: Write failing tests for TimeUtilScript and ConfigCheckScript**
- [ ] **Step 2: Run tests to verify they fail**
- [ ] **Step 3: Implement utility scripts**
- [ ] **Step 4: Run tests to verify they pass**
- [ ] **Step 5: Commit**

---

## Chunk 4: CLI and Integration

### Task 15: CLI Entry Point

**Files:**
- Create: `src/main.py`

- [ ] **Step 1: Implement CLI with argparse (list scripts, run script, specify config)**
- [ ] **Step 2: Test CLI manually with `python -m src.main --list` and `python -m src.main run error_analysis`**
- [ ] **Step 3: Commit**

### Task 16: Final Integration Test

- [ ] **Step 1: Run full test suite `python -m pytest tests/ -v`**
- [ ] **Step 2: Verify all tests pass**
- [ ] **Step 3: Final commit**
