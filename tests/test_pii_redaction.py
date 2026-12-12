"""PII 脱敏（G-06）：外部模型请求里不能出现手机号/邮箱/身份证/住址。"""

from __future__ import annotations

import pytest

from client.llm import LLMClient
from config.settings import Settings
from core.pii import contains_pii, redact_pii, redact_pii_with_stats


def test_redact_removes_direct_contact_fields() -> None:
    text = (
        "姓名：张明\n"
        "手机：13800001111\n"
        "邮箱：zhangming@example.com\n"
        "身份证：110101199001011234\n"
        "现居：北京市海淀区中关村大街1号院3号楼\n"
    )
    cleaned = redact_pii(text)

    assert "13800001111" not in cleaned
    assert "zhangming@example.com" not in cleaned
    assert "110101199001011234" not in cleaned
    assert "中关村大街1号" not in cleaned
    assert "[手机号]" in cleaned
    assert "[邮箱]" in cleaned
    assert "[身份证]" in cleaned
    assert "[住址]" in cleaned
    assert not contains_pii(cleaned)


def test_redact_keeps_non_pii_fields_needed_for_screening() -> None:
    text = "姓名：李四\n毕业院校：北京邮电大学\n专业：计算机科学与技术\n技能：Python、Kubernetes"
    cleaned = redact_pii(text)
    # 院校/专业/技能是筛选依据，不能被当成住址或联系方式抹掉。
    assert "北京邮电大学" in cleaned
    assert "计算机科学与技术" in cleaned
    assert "Kubernetes" in cleaned


def test_redact_stats_count_each_type() -> None:
    _, stats = redact_pii_with_stats("13800001111 13900002222 a@b.com")
    assert stats["phone"] == 2
    assert stats["email"] == 1


def _live_settings(**overrides) -> Settings:
    values = dict(
        _env_file=None,
        llm_mode="live",
        openai_api_key="test-key",
        llm_model="openai/gpt-4o-mini",
        llm_providers='[{"name":"p","model":"openai/gpt-4o-mini","api_base":"http://x/v1","api_key":"k"}]',
    )
    values.update(overrides)
    return Settings(**values)


@pytest.mark.asyncio
async def test_llm_client_redacts_before_external_call() -> None:
    client = LLMClient(_live_settings())
    captured: dict[str, str] = {}

    async def fake_call(provider, *, system, user, temperature, max_tokens):
        captured["user"] = user
        return {"candidate_names": []}

    client._call_litellm = fake_call  # type: ignore[method-assign]
    await client.complete_json(system="sys", user="联系 13800001111 或 a@b.com")

    assert "13800001111" not in captured["user"]
    assert "a@b.com" not in captured["user"]


@pytest.mark.asyncio
async def test_local_model_skips_redaction() -> None:
    client = LLMClient(_live_settings(llm_mode="local"))
    captured: dict[str, str] = {}

    async def fake_call(provider, *, system, user, temperature, max_tokens):
        captured["user"] = user
        return {"ok": 1}

    client._call_litellm = fake_call  # type: ignore[method-assign]
    await client.complete_json(system="sys", user="联系 13800001111")

    assert "13800001111" in captured["user"]

# --------------------------------------------------------------------- 加固回归
# 2026-12-12 OWASP API 审查：覆盖此前被绕过的分隔/括号/全角/英文变体，
# 并保护机构名不被误判为住址。

@pytest.mark.parametrize(
    "raw",
    [
        "138 0000 1111",
        "138-0000-1111",
        "138 0000-1111",
        "+86 13800001111",
        "+86-13800001111",
        "(86)13800001111",
        "(86) 13800001111",
        "86 13800001111",
    ],
    ids=lambda v: v.replace(" ", "_").replace("-", "H"),
)
def test_phone_variants_are_redacted(raw: str) -> None:
    cleaned = redact_pii(f"联系 {raw} 谢谢")
    assert raw not in cleaned, f"手机号变体未被脱敏: {raw!r} -> {cleaned!r}"
    assert "[手机号]" in cleaned


@pytest.mark.parametrize(
    "raw",
    [
        "110101199001011234",
        "110101 1990 0101 1234",
        "110101-1990-0101-1234",
        "11010119900101123X",
        "11010119900101123x",
        "11010119900101123Ｘ",
    ],
    ids=lambda v: v.replace(" ", "_").replace("-", "H"),
)
def test_id_card_variants_are_redacted(raw: str) -> None:
    cleaned = redact_pii(f"身份证号 {raw} 复印件")
    assert raw not in cleaned, f"身份证变体未被脱敏: {raw!r} -> {cleaned!r}"
    assert "[身份证]" in cleaned


@pytest.mark.parametrize(
    "raw",
    [
        "010-12345678",
        "010 12345678",
        "010-1234 5678",
        "(010)12345678",
        "(010) 12345678",
        "0755-1234567",
        "021-1234-5678",
    ],
    ids=lambda v: v.replace(" ", "_").replace("-", "H").replace("(", "L").replace(")", "R"),
)
def test_landline_variants_are_redacted(raw: str) -> None:
    cleaned = redact_pii(f"座机 {raw} 请留言")
    assert raw not in cleaned, f"座机变体未被脱敏: {raw!r} -> {cleaned!r}"
    assert "[电话]" in cleaned


@pytest.mark.parametrize(
    "raw",
    [
        "深圳市南山区科技园",
        "深圳市南山区科技园区",
        "上海市浦东新区张江高科技园区",
        "北京市朝阳区建国路88号",
        "广东省深圳市福田区福华三路88号卓越世纪中心A座42层",
        "北京市海淀区中关村大街1号院3号楼",
        "No.1 Zhongguancun St, Haidian",
        "88 JianGuo Road, Beijing",
    ],
    ids=lambda v: v[:12].replace(" ", "_").replace(",", ""),
)
def test_address_variants_are_redacted(raw: str) -> None:
    cleaned = redact_pii(f"现居 {raw} 附近")
    assert raw not in cleaned, f"住址变体未被脱敏: {raw!r} -> {cleaned!r}"
    assert "[住址]" in cleaned


@pytest.mark.parametrize(
    "raw",
    [
        "北京邮电大学",
        "北京协和医院",
        "中国平安保险公司",
        "阿里巴巴集团",
        "中国工商银行",
        "北京航空航天大学",
        "复旦大学附属中山医院",
    ],
)
def test_institutions_not_treated_as_address(raw: str) -> None:
    cleaned = redact_pii(f"毕业院校 {raw} 计算机专业")
    assert raw in cleaned, f"机构名被误判为住址: {raw!r} -> {cleaned!r}"
    assert "[住址]" not in cleaned


def test_contains_pii_detects_variants() -> None:
    """contains_pii 必须用修复后的正则，否则绕过的 PII 检不出来（假阴性）。"""
    variants = [
        "138 0000 1111",
        "110101 1990 0101 1234",
        "010-1234 5678",
        "深圳市南山区科技园",
    ]
    for raw in variants:
        assert contains_pii(raw), f"contains_pii 未检出变体: {raw!r}"


def test_redact_stats_address_en_counted() -> None:
    _, stats = redact_pii_with_stats("住址 No.1 Zhongguancun St, Haidian")
    assert stats.get("address_en", 0) >= 1


def test_email_length_capped_no_runaway() -> None:
    """超长本地部分：正则只匹配前 64 字符的合法邮箱子串，不发生 ReDoS。"""
    long_local = "a" * 200 + "@example.com"
    cleaned = redact_pii(long_local)
    # 200 个 a 中末 64 个 + @example.com 构成合法邮箱，应被脱敏
    assert "[邮箱]" in cleaned
    assert "@example.com" not in cleaned

# --------------------------------------------------------------------- 防御性脱敏
# 三个安全加固建议的回归。

def test_system_prompt_with_pii_is_auto_redacted() -> None:
    """system 含 PII 时 _redact_system 自动脱敏（防御性，防调用方把简历拼进 system）。"""
    client = LLMClient(_live_settings())
    system = "请解析这份简历：手机 13800001111，邮箱 a@b.com"
    cleaned = client._redact_system(system)
    assert "13800001111" not in cleaned
    assert "a@b.com" not in cleaned
    assert "[手机号]" in cleaned
    assert "[邮箱]" in cleaned


def test_system_prompt_clean_is_unchanged() -> None:
    """system 不含 PII 时原样返回，不记误报。"""
    client = LLMClient(_live_settings())
    system = "你是简历解析助手，输出 JSON。"
    assert client._redact_system(system) == system


def test_system_redaction_skipped_in_local_mode() -> None:
    """local 模式跳过 system 脱敏（数据不出机器）。"""
    client = LLMClient(_live_settings(llm_mode="local"))
    system = "手机 13800001111"
    assert client._redact_system(system) == system


@pytest.mark.asyncio
async def test_vision_warns_when_not_local_mode(caplog) -> None:
    """非 local 模式下 complete_vision 记 warning：图片 PII 无法正则脱敏。"""
    import base64
    import sys
    import types

    # 注入 fake litellm，避免真实依赖
    fake = types.ModuleType("litellm")

    class _Resp:
        class message:
            content = "截图内容"
        choices = [type("c", (), {"message": message})()]

    fake.completion = lambda **kw: _Resp()
    fake.suppress_debug_info = True
    fake.set_verbose = False
    sys.modules["litellm"] = fake
    try:
        client = LLMClient(_live_settings(llm_vision_model="gpt-4o"))
        with caplog.at_level("WARNING", logger="client.llm"):
            result = await client.complete_vision(
                image_bytes=b"\x89PNG\r\n",
                system="转录截图",
                user="读图",
            )
        assert result == "截图内容"
        assert any("vision_external_no_redaction" in r.message for r in caplog.records)
    finally:
        sys.modules.pop("litellm", None)


def test_settings_local_mode_with_external_base_logs_error(caplog) -> None:
    """LLM_MODE=local + 外部 api_base 记 error：脱敏跳过却外发，最危险的静默泄漏。"""
    with caplog.at_level("ERROR", logger="config.settings"):
        Settings(
            _env_file=None,
            llm_mode="local",
            llm_providers='[{"name":"p","model":"openai/gpt-4o","api_base":"https://api.openai.com/v1","api_key":"k"}]',
        )
    assert any("local_mode_with_external_base" in r.message for r in caplog.records)


def test_settings_local_mode_with_internal_base_silent(caplog) -> None:
    """LLM_MODE=local + 内网 api_base 静默通过。"""
    with caplog.at_level("ERROR", logger="config.settings"):
        Settings(
            _env_file=None,
            llm_mode="local",
            llm_providers='[{"name":"p","model":"openai/gpt-4o","api_base":"http://127.0.0.1:8000/v1","api_key":"k"}]',
        )
    assert not any("local_mode_with_external_base" in r.message for r in caplog.records)


def test_settings_live_mode_with_external_base_silent(caplog) -> None:
    """LLM_MODE=live + 外部 api_base 正常，不告警。"""
    with caplog.at_level("ERROR", logger="config.settings"):
        Settings(
            _env_file=None,
            llm_mode="live",
            llm_providers='[{"name":"p","model":"openai/gpt-4o","api_base":"https://api.openai.com/v1","api_key":"k"}]',
        )
    assert not any("local_mode_with_external_base" in r.message for r in caplog.records)
