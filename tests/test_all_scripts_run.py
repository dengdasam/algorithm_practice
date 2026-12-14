"""全仓库冒烟测试

保证每个 .py 文件都能以 __main__ 方式独立跑通、退出码为 0、
且不往 stderr 写任何东西。这样「新增/修改示例后忘了让它能跑」
会立刻在 CI 里失败。
"""
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

SKIP_DIRS = {".git", "__pycache__", "tests", "venv", ".venv", ".idea"}


def collect_scripts():
    scripts = []
    for root, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            if f.endswith(".py"):
                scripts.append(os.path.join(root, f))
    return sorted(scripts)


SCRIPTS = collect_scripts()


def _rel(p):
    return os.path.relpath(p, ROOT).replace("\\", "/")


def test_仓库里至少有80个示例():
    """防止 os.walk 路径出问题导致「零个测试全部通过」的假绿"""
    assert len(SCRIPTS) >= 80, f"只找到 {len(SCRIPTS)} 个脚本，路径可能不对"


@pytest.mark.parametrize("path", SCRIPTS, ids=_rel)
def test_脚本能独立运行(path):
    """以脚本所在目录为 cwd 运行，模拟「进目录再 python xxx.py」"""
    result = subprocess.run(
        [sys.executable, os.path.basename(path)],
        cwd=os.path.dirname(path),
        capture_output=True,
        text=True,
        timeout=60,
    )

    assert result.returncode == 0, (
        f"{_rel(path)} 退出码 {result.returncode}\n"
        f"--- stderr ---\n{result.stderr}"
    )
    assert not result.stderr.strip(), (
        f"{_rel(path)} 往 stderr 输出了内容：\n{result.stderr}"
    )
    assert result.stdout.strip(), f"{_rel(path)} 没有任何输出"
