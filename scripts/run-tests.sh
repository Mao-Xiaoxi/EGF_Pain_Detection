#!/usr/bin/env bash
# 一键测试脚本：AI 参数校验、Docker 后端集成测试、前端 Vitest 单元测试。
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "==> AI 服务：参数校验单元测试"
(cd ai_service && PYTHONPATH=. python -m pytest tests/ -q)

echo "==> 后端：Docker 集成测试"
docker compose run --rm --no-deps backend sh -c \
  "pip install -q pytest pytest-cov -r requirements-dev.txt && PYTHONPATH=. pytest tests/ -v --tb=short"

echo "==> 前端：Vitest 单元测试"
(cd frontend && npm install --silent && npm run test)

echo "全部测试流程完成。"
