"""把精选 Markdown 组装成 MkDocs 文档站源码。

为什么是「构建时生成」而不是「复制一份提交进仓库」：

- 产品介绍、快速开始、IT 手册是仓库里的原始文档，站点必须跟它们同一份来源；
- 复制一份提交，早晚出现「网页更新了、仓库文档没更新」或反过来；
- 每次构建重新读取、改写站内链接、复制截图与流程图，源文档改了站点自动跟着变。

只发布对外可看的页面。交付报告、质量审计、设计稿、内部排障记录不进站点。
新增文档要发布时，在 ``PAGES`` 里加一行；如果已发布文档链到了未收录的
本地 Markdown，构建会直接失败，避免上线一个 404 链接。
"""

from __future__ import annotations

import os
import posixpath
import re
import shutil
import sys
from pathlib import Path, PurePosixPath

import yaml

BASE_DIR = Path(__file__).resolve().parents[1]
OUT_DIR = BASE_DIR / "site_src"
CONTENT_DIR = OUT_DIR / "content"

#: (仓库内源文件, 站点内路径, 导航标题)
PAGES: tuple[tuple[str, str, str], ...] = (
    ("docs/index.md", "index.md", "首页"),
    ("docs/product/产品介绍.md", "product/index.md", "产品介绍"),
    ("docs/product/核心功能.md", "product/features.md", "核心功能"),
    ("docs/product/业务流程.md", "product/flow.md", "业务流程"),
    ("docs/product/使用场景.md", "product/scenarios.md", "使用场景"),
    ("docs/product/产品边界与安全.md", "product/boundaries.md", "边界与安全"),
    ("docs/guide/快速开始_非技术版.md", "guide/quick-start.md", "快速开始"),
    ("docs/guide/HR日常使用手册.md", "guide/hr-daily.md", "HR 日常使用"),
    ("docs/guide/部门主管使用手册.md", "guide/supervisor.md", "部门主管"),
    ("docs/guide/纯邮件模式教程.md", "guide/email-only.md", "纯邮件链路"),
    ("docs/guide/飞书链路_完整配置.md", "guide/feishu-setup.md", "飞书链路"),
    ("docs/guide/钉钉链路_完整配置.md", "guide/dingtalk-setup.md", "钉钉链路"),
    ("docs/guide/常见问题.md", "guide/faq.md", "常见问题"),
    ("docs/guide/IT管理员配置手册.md", "guide/it-admin.md", "IT 管理员手册"),
    ("docs/ops/交给IT的部署说明.md", "ops/it-handoff.md", "交给 IT 的部署说明"),
    ("docs/ops/deployment.md", "ops/deployment.md", "部署手册"),
    ("docs/ops/PostgreSQL运维.md", "ops/postgresql.md", "PostgreSQL 运维"),
    ("docs/ops/备份与恢复.md", "ops/backup-restore.md", "备份与恢复"),
    ("docs/ops/故障排查.md", "ops/troubleshooting.md", "故障排查"),
    ("docs/ops/Resend邮件链路.md", "ops/resend.md", "Resend 邮件链路"),
    ("docs/API.md", "api.md", "API 文档"),
)

NAV_GROUPS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("产品", ("product/index.md", "product/features.md", "product/flow.md", "product/scenarios.md", "product/boundaries.md")),
    ("使用教程", ("guide/quick-start.md", "guide/hr-daily.md", "guide/supervisor.md", "guide/feishu-setup.md", "guide/dingtalk-setup.md", "guide/email-only.md", "guide/faq.md")),
    ("管理员", ("guide/it-admin.md",)),
    ("部署与运维", ("ops/it-handoff.md", "ops/deployment.md", "ops/postgresql.md", "ops/backup-restore.md", "ops/troubleshooting.md", "ops/resend.md")),
    ("开发与接口", ("api.md",)),
)

#: 站点地址不写死：GitHub Actions 里用 GITHUB_REPOSITORY 推断；本地构建留空。
#: 需要固定时用 DOCS_SITE_URL 覆盖，例如 https://<org>.github.io/<repo>/。
FALLBACK_REPO_URL = "https://gitee.com/ncepu-bj/hr-ai-robot"

_LINK_RE = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)]+)\)")
_IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
_SRC_RE = re.compile(r'src="([^"]+)"')
_HREF_RE = re.compile(r'href="([^"]+)"')
_SCHEME_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")


def _site_url() -> str:
    explicit = (os.environ.get("DOCS_SITE_URL") or "").strip()
    if explicit:
        return explicit.rstrip("/") + "/"
    repo = (os.environ.get("GITHUB_REPOSITORY") or "").strip()
    owner, _, name = repo.partition("/")
    if not owner or not name:
        return ""
    if name.lower() == f"{owner.lower()}.github.io":
        return f"https://{owner.lower()}.github.io/"
    return f"https://{owner.lower()}.github.io/{name}/"


def _repo_url() -> str:
    explicit = (os.environ.get("DOCS_REPO_URL") or "").strip()
    if explicit:
        return explicit
    server = (os.environ.get("GITHUB_SERVER_URL") or "https://github.com").rstrip("/")
    repo = (os.environ.get("GITHUB_REPOSITORY") or "").strip()
    return f"{server}/{repo}" if repo else FALLBACK_REPO_URL


def _page_url(site_path: str) -> str:
    """站点内文件 → MkDocs 目录式 URL 的目录部分。"""
    path = PurePosixPath(site_path)
    if path.name == "index.md":
        return str(path.parent) if str(path.parent) != "." else ""
    return str(path.with_suffix(""))


def _asset_url(path_part: str, source: PurePosixPath, site_path: str) -> str | None:
    resolved = PurePosixPath(posixpath.normpath(posixpath.join(str(source.parent), path_part)))
    parts = resolved.parts
    if len(parts) >= 3 and parts[0] == "docs" and parts[1] == "assets":
        target = PurePosixPath("assets", *parts[2:])
        return posixpath.relpath(str(target), start=_page_url(site_path) or ".")
    return None


def _rewrite_links(text: str, source: PurePosixPath, site_path: str) -> str:
    """把源文档里的相对 .md 链接、图片和静态资源改写成站点地址。"""
    source_to_site = {PurePosixPath(src): dst for src, dst, _ in PAGES}
    out_lines: list[str] = []
    in_fence = False

    for line in text.splitlines():
        stripped = line.lstrip()
        if stripped.startswith(("```", "~~~")):
            in_fence = not in_fence
            out_lines.append(line)
            continue
        if in_fence:
            out_lines.append(line)
            continue

        def replace_link(match: re.Match[str]) -> str:
            label, target = match.group(1), match.group(2).strip()
            if not target or target.startswith("#") or _SCHEME_RE.match(target):
                return match.group(0)
            path_part, _, anchor = target.partition("#")
            asset = _asset_url(path_part, source, site_path)
            if asset is not None:
                return f"[{label}]({asset}{'#' + anchor if anchor else ''})"
            if not path_part.endswith(".md"):
                return match.group(0)
            resolved = PurePosixPath(
                posixpath.normpath(posixpath.join(str(source.parent), path_part))
            )
            destination = source_to_site.get(resolved)
            if destination is None:
                raise SystemExit(
                    f"文档站构建失败：{source} 链接到未收录的文档 {path_part}。"
                    "请在 scripts/build_docs_site.py 的 PAGES 里登记后再发布。"
                )
            # 输出相对 .md 链接，MkDocs 会按目录式 URL 自动转换；直接写目录 URL
            # 会让 MkDocs 认为目标文件不存在并在构建日志里刷警告。
            relative_md = posixpath.relpath(destination, start=str(PurePosixPath(site_path).parent))
            return f"[{label}]({relative_md}{'#' + anchor if anchor else ''})"

        def replace_image(match: re.Match[str]) -> str:
            alt, target = match.group(1), match.group(2).strip()
            if _SCHEME_RE.match(target):
                return match.group(0)
            asset = _asset_url(target, source, site_path)
            return f"![{alt}]({asset})" if asset else match.group(0)

        def replace_src(match: re.Match[str]) -> str:
            target = match.group(1)
            if _SCHEME_RE.match(target) or target.startswith(("//", "#")):
                return match.group(0)
            asset = _asset_url(target, source, site_path)
            return f'src="{asset}"' if asset else match.group(0)

        def replace_href(match: re.Match[str]) -> str:
            target = match.group(1)
            if _SCHEME_RE.match(target) or target.startswith(("//", "#")):
                return match.group(0)
            path_part, _, anchor = target.partition("#")
            if not path_part.endswith(".md"):
                return match.group(0)
            resolved = PurePosixPath(
                posixpath.normpath(posixpath.join(str(source.parent), path_part))
            )
            destination = source_to_site.get(resolved)
            if destination is None:
                return match.group(0)
            relative_md = posixpath.relpath(destination, start=str(PurePosixPath(site_path).parent))
            return f'href="{relative_md}{"#" + anchor if anchor else ""}"'

        line = _IMAGE_RE.sub(replace_image, line)
        line = _LINK_RE.sub(replace_link, line)
        line = _SRC_RE.sub(replace_src, line)
        line = _HREF_RE.sub(replace_href, line)
        out_lines.append(line)

    return "\n".join(out_lines) + "\n"


def _nav() -> list[dict[str, object]]:
    titles = {site_path: title for _, site_path, title in PAGES}
    nav: list[dict[str, object]] = [{"首页": "index.md"}]
    for group, paths in NAV_GROUPS:
        nav.append({group: [{titles[path]: path} for path in paths]})
    return nav


def _build_config() -> dict:
    site_url = _site_url()
    repo_url = _repo_url()
    config: dict = {
        "site_name": "AI-HR 简历筛选与面试邀约",
        "site_description": "面向企业的 AI 简历筛选与面试邀约自动化系统：收简历、解析筛选、部门分发、HR 审批与候选人回执",
        "repo_name": "GitHub",
        "docs_dir": "content",
        "site_dir": "site",
        "use_directory_urls": True,
        "theme": {
            "name": "material",
            "language": "zh",
            "custom_dir": "theme",
            "logo": "assets/brand/logo.svg",
            "favicon": "assets/brand/favicon.svg",
            "font": False,
            "features": [
                # 不用顶部横向页签：一级导航放进左侧栏，作为可折叠的全局目录。
                # 也不能开 navigation.sections —— 它会把一级项固定成不可折叠的标题。
                "navigation.top",
                "navigation.tracking",
                "search.suggest",
                "search.highlight",
                "search.share",
                "content.code.copy",
                "content.tabs.link",
                "toc.follow",
            ],
            "palette": [
                {
                    "scheme": "default",
                    "primary": "white",
                    "accent": "blue",
                    "toggle": {"icon": "material/brightness-7", "name": "切换到深色模式"},
                },
                {
                    "scheme": "slate",
                    "primary": "slate",
                    "accent": "light blue",
                    "toggle": {"icon": "material/brightness-4", "name": "切换到浅色模式"},
                },
            ],
        },
        "extra_css": ["assets/stylesheets/extra.css"],
        "extra_javascript": ["assets/javascripts/extra.js"],
        "nav": _nav(),
        "markdown_extensions": [
            "admonition",
            "attr_list",
            "def_list",
            "md_in_html",
            "tables",
            "toc",
            "pymdownx.details",
            "pymdownx.superfences",
            "pymdownx.tabbed",
            "pymdownx.mark",
        ],
        "validation": {
            "links": {
                "anchors": "warn",
                "absolute_links": "relative_to_docs",
            }
        },
    }
    if site_url:
        config["site_url"] = site_url
    if repo_url:
        config["repo_url"] = repo_url
    return config


def _copy_tree(source: Path, target: Path) -> None:
    if not source.exists():
        raise SystemExit(f"文档站构建失败：找不到资源目录 {source}")
    shutil.copytree(source, target, dirs_exist_ok=True)


def build(out_dir: Path = OUT_DIR) -> Path:
    content_dir = out_dir / "content"
    if out_dir.exists():
        for child in out_dir.iterdir():
            if child.name == ".gitignore":
                continue
            if child.is_dir():
                shutil.rmtree(child)
            else:
                child.unlink()
    content_dir.mkdir(parents=True, exist_ok=True)

    for source_path, site_path, _title in PAGES:
        source = BASE_DIR / source_path
        if not source.exists():
            raise SystemExit(f"文档站构建失败：找不到源文件 {source_path}")
        text = source.read_text(encoding="utf-8")
        rewritten = _rewrite_links(text, PurePosixPath(source_path), site_path)
        target = content_dir / site_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(rewritten, encoding="utf-8")

    _copy_tree(BASE_DIR / "docs" / "assets", content_dir / "assets")
    _copy_tree(BASE_DIR / "docs" / "site_theme", out_dir / "theme")
    (out_dir / "mkdocs.yml").write_text(
        yaml.safe_dump(_build_config(), allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )
    return out_dir


if __name__ == "__main__":
    target_dir = build()
    print(f"文档站源码已生成：{target_dir}")
    print(f"本地预览：cd {target_dir} && mkdocs serve")
    sys.exit(0)
