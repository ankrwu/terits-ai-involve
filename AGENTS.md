# AGENTS.md - Terits AI俄罗斯方块训练系统

本文档为在Terits AI俄罗斯方块训练系统上工作的智能编码助手提供指南。

## 概述

Terits是一个使用遗传算法训练AI玩俄罗斯方块的全栈Web应用。前端是React应用，后端是FastAPI Python服务器。系统支持通过WebSocket实时监控训练进度、多进程并行训练和模型管理。

**项目结构:**
- `/frontend` - React应用 (Create React App)
- `/backend` - FastAPI Python应用
- `/saved_models` - 保存的AI模型文件
- `start.sh` / `stop.sh` - 启动/停止整个系统的便捷脚本

## 构建与运行命令

### 完整系统
```bash
./start.sh      # 启动后端和前端服务
./stop.sh       # 停止所有服务
```

### 前端 (React)
```bash
cd frontend
npm start       # 启动开发服务器 (端口 3002)
npm build       # 构建生产版本
npm test        # 运行测试 (Jest via react-scripts)
npm run eject   # 从Create React App弹出 (不推荐)
```

### 后端 (FastAPI)
```bash
cd backend

# 开发服务器
uvicorn app.main:app --reload --host 0.0.0.0 --port 8080

# 生产服务器 (无热重载)
uvicorn app.main:app --host 0.0.0.0 --port 8080
```

### Python环境
```bash
# 创建虚拟环境 (start.sh自动完成)
python3 -m venv venv
source venv/bin/activate
pip install -r backend/requirements.txt
```

## 代码检查与测试

### 前端测试
前端使用Create React App内置的测试框架(Jest)。
- 运行所有测试: `npm test`
- 在监视模式下运行测试: `npm test -- --watch`
- 运行特定测试文件: `npm test -- --testPathPattern=src/path/to/test.js`
- 运行文件中的单个测试: `npm test -- --testNamePattern="test description"`

### 后端测试
目前未配置测试框架。建议添加 `pytest`:

```bash
# 建议设置
pip install pytest pytest-asyncio pytest-cov

# 运行所有测试
pytest backend/tests/

# 运行特定测试文件
pytest backend/tests/test_module.py

# 运行特定测试函数
pytest backend/tests/test_module.py::test_function

# 运行覆盖率测试
pytest --cov=backend tests/
```

### 代码质量
**Python:** 未配置代码检查器/格式化器。建议添加:
- `black` 用于格式化
- `isort` 用于导入排序
- `flake8` 或 `ruff` 用于代码检查

**JavaScript:** ESLint通过react-scripts配置(扩展react-app)。无需额外设置。

## 代码风格指南

### Python
- **缩进:** 4个空格 (不使用制表符)
- **行长:** ~80-100个字符 (参考现有代码)
- **命名:**
  - 变量/函数: `snake_case`
  - 类: `CamelCase`
  - 常量: `UPPER_SNAKE_CASE`
  - 私有成员: `_leading_underscore`
- **导入:** 按以下顺序分组:
  1. 标准库导入
  2. 第三方导入
  3. 本地应用导入
  组间用空行分隔。
- **类型提示:** 广泛使用Python类型提示 (如现有代码所示)。
- **文档字符串:** 使用三引号字符串，包含中文描述 (英文也可接受)。遵循现有格式: 简要描述, Args, Returns。
- **错误处理:** 尽可能使用特定异常类型的`try/except`。避免使用裸`except:`。
- **字符串引号:** 文档字符串使用双引号`"`，字符串字面量使用单引号`'` (参考现有代码)。

### JavaScript/React
- **缩进:** 2个空格 (按照Create React App规范)
- **行长:** ~80-100个字符
- **命名:**
  - 变量/函数: `camelCase`
  - 组件: `PascalCase`
  - 常量: `UPPER_SNAKE_CASE`
- **导入:** 先导入React，然后是第三方库，最后是本地导入。
- **Hooks:** 根据需要使用`useState`, `useEffect`, `useCallback`。遵循React最佳实践。
- **错误处理:** 对异步操作使用`try/catch`。设置错误状态并向用户显示。
- **字符串引号:** JS字符串使用单引号`'`，JSX属性使用双引号`"`。

### 通用规则
- **注释:** 使用中文注释 (英文也可接受)。保持注释简洁相关。
- **文件头部:** 每个Python文件都以描述其功能的多行文档字符串开头 (使用中文)。
- **函数头部:** 每个函数都应有描述其功能、参数和返回值的文档字符串。
- **一致性:** 遵循代码库中的现有模式。如有疑问，模仿附近的代码。

## 错误处理模式

### Python后端
- 对API错误使用FastAPI的`HTTPException`。
- 对文件操作、网络调用等使用`try/except`块。
- 适当记录错误（当前使用print语句；考虑添加适当的日志记录）。
- 返回有意义的中文错误消息。

### JavaScript前端
- 使用React状态跟踪和显示错误（`error`状态）。
- 将API调用包装在`try/catch`块中。
- 显示用户友好的错误消息（中文）。
- 使用WebSocket错误处理程序自动重新连接。

## 导入约定

### Python
```python
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import os
import time

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from ..core.training.manager import get_training_manager
```

### JavaScript
```javascript
import React, { useState, useCallback, useEffect } from 'react';
import Layout from './components/Layout';
import Game from './components/Game';
import * as api from './services/api';
```

## 文档

- **README.md:** 根目录下的综合中文文档。
- **CODEBUDDY.md:** CodeBuddy的额外项目指导。
- **API文档:** FastAPI自动生成于 `/docs` 和 `/redoc`。
- **代码内文档:** 模块、类和函数的中文文档字符串。
- **提交消息:** 使用描述性的中文或英文消息。

## 附加说明

- **Cursor/Copilot规则:** 未找到 `.cursorrules` 或 `.github/copilot-instructions.md`。
- **Git钩子:** 未配置预提交钩子。
- **CI/CD:** 未找到CI配置。
- **环境变量:** 前端使用 `.env` 文件进行端口配置。后端未来可能使用环境变量。
- **保存的模型:** 存储在 `/saved_models` 中的JSON文件。除非明确请求，否则不要提交它们。

## 建议的改进

1. 使用 `pytest` 添加Python测试
2. 添加代码检查和格式化 (black, isort, flake8)
3. 添加日志记录配置
4. 添加CI/CD流水线 (GitHub Actions)
5. 使用 `mypy` 或 `pyright` 添加类型检查
6. 添加端到端测试 (Cypress/Playwright)

---

*最后更新: March 13, 2026*