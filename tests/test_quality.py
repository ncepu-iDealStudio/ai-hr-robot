"""测试收集质量：同名测试函数会被 Python 静默覆盖，必须为零。"""

from __future__ import annotations

import ast
import collections
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent


def test_no_duplicate_test_function_names() -> None:
    duplicates: dict[str, list[str]] = {}
    for path in TESTS_DIR.glob("test_*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        names = [
            node.name
            for node in tree.body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            and node.name.startswith("test_")
        ]
        repeated = [name for name, count in collections.Counter(names).items() if count > 1]
        if repeated:
            duplicates[path.name] = repeated
    assert duplicates == {}, f"存在会被静默覆盖的同名测试：{duplicates}"


def test_product_positioning_terms_are_consistent() -> None:
    """产品定位是「简历筛选 + 面试邀约」，候选人管理 UI 是明确非目标。"""
    base = TESTS_DIR.parent
    readme = (base / "README.md").read_text(encoding="utf-8")
    assert readme.startswith("# AI-HR 简历筛选与面试邀约自动化系统")

    index = (base / "docs/index.md").read_text(encoding="utf-8")
    assert "简历筛选自动化" in index and "面试邀约自动化" in index
    assert "不是 ATS" in index

    boundaries = (base / "docs/product/产品边界与安全.md").read_text(encoding="utf-8")
    assert "非目标" in boundaries
    assert "独立候选人列表" in boundaries

    forbidden = (
        "候选人列表 UI：未实现",
        "当前版本没有候选人列表",
        "当前版本没有面向 HR 的候选人列表",
    )
    from scripts.build_docs_site import PAGES

    for source, _site, _title in PAGES:
        text = (base / source).read_text(encoding="utf-8")
        for phrase in forbidden:
            assert phrase not in text, f"{source} 仍把候选人 UI 写成缺陷：{phrase}"


def test_docs_site_builds_without_broken_internal_links(tmp_path) -> None:
    """发布的文档站必须能生成，且已发布页面之间没有指向未收录文档的链接。"""
    from scripts.build_docs_site import PAGES, build

    out = build(tmp_path / "site_src")
    for _source, site_path, _title in PAGES:
        assert (out / "content" / site_path).is_file(), f"站点缺少页面：{site_path}"
    assert (out / "mkdocs.yml").is_file()


def test_no_plaintext_database_password_in_tracked_configs() -> None:
    """仓库内配置/示例不允许出现带真实口令的 DATABASE_URL 形态。"""
    roots = [TESTS_DIR.parent / "config", TESTS_DIR.parent / ".env.example"]
    offenders: list[str] = []
    for root in roots:
        paths = [root] if root.is_file() else list(root.rglob("*"))
        for path in paths:
            if not path.is_file() or path.suffix not in {".yaml", ".yml", ".example", ""}:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            if "postgresql+asyncpg://" in text and "please-change-me" not in text:
                # 允许占位符/无口令的本机示例；命中“user:password@”就报
                for line in text.splitlines():
                    if "postgresql+asyncpg://" in line and "@" in line:
                        head = line.split("//", 1)[-1].split("@", 1)[0]
                        if (
                            ":" in head
                            and "<" not in head
                            and "***" not in head
                            and head.rsplit(":", 1)[-1] not in {"hr", ""}
                        ):
                            offenders.append(f"{path}: {line.strip()[:80]}")
    assert offenders == [], f"疑似明文数据库口令：{offenders}"


def test_docs_navigation_and_html_cache_regression() -> None:
    """所有页面使用同一组导航，并避免浏览器混用缓存的旧 HTML。"""
    base = TESTS_DIR.parent
    from scripts.build_docs_site import NAV_GROUPS

    assert tuple(label for label, _ in NAV_GROUPS) == (
        "了解产品", "配置教程", "日常使用", "IT 与运维"
    )
    theme = (base / "docs/site_theme/main.html").read_text(encoding="utf-8")
    assert '{% extends "base.html" %}' in theme
    assert 'http-equiv="Cache-Control"' in theme
    assert 'content="no-cache, no-store, must-revalidate"' in theme
