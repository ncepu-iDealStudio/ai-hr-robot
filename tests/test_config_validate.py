"""``service/config_validate.py`` 中 MAIL_MODE / MAIL_PROVIDER / MAIL_INBOUND_PROVIDER
的校验回归。

覆盖两类历史问题：
1. enum 报错不复显输入、全角空格不归一、mock/off 无解释；
2. ``collect`` 对邮件段无跨字段组合校验，``MAIL_MODE=live`` 却缺通道依赖也能存盘。
"""

from __future__ import annotations

import pytest

from config.settings import Settings
from service import config_validate as cv


# --------------------------------------------------------------------------- #
# 问题 2：enum 边界输入与错误文案
# --------------------------------------------------------------------------- #
def test_enum_normalizes_fullwidth_space() -> None:
    """全角空格（中文输入法常见）应被归一，不应误判非法。"""
    mail_mode = cv.find("MAIL_MODE")
    assert mail_mode is not None
    assert cv.coerce(mail_mode, " live\u3000") == "live"
    assert cv.coerce(mail_mode, "\u3000mock ") == "mock"


def test_enum_error_echoes_input_and_explains_values() -> None:
    """报错要回显用户实际输入，并解释 mock/off 的差异。"""
    mail_mode = cv.find("MAIL_MODE")
    assert mail_mode is not None
    with pytest.raises(cv.FieldError) as exc:
        cv.coerce(mail_mode, "LIVE")
    msg = str(exc.value)
    assert "收到「LIVE」" in msg
    assert "mock" in msg and "off" in msg
    assert "不真发" in msg or "完全不处理" in msg


def test_enum_error_echoes_input_for_provider() -> None:
    provider = cv.find("MAIL_PROVIDER")
    assert provider is not None
    with pytest.raises(cv.FieldError) as exc:
        cv.coerce(provider, "Resend")
    assert "收到「Resend」" in str(exc.value)


# --------------------------------------------------------------------------- #
# 问题 1：MAIL_MODE=live 的组合依赖校验
# --------------------------------------------------------------------------- #
def test_live_missing_smtp_and_imap_is_rejected() -> None:
    errors = cv._email_combination_errors(
        {"MAIL_MODE": "live", "MAIL_PROVIDER": "smtp", "MAIL_INBOUND_PROVIDER": "imap"}
    )
    assert errors
    joined = " ".join(errors)
    assert "SMTP" in joined and "IMAP" in joined


def test_live_smtp_and_imap_complete_is_ok() -> None:
    errors = cv._email_combination_errors(
        {
            "MAIL_MODE": "live",
            "MAIL_PROVIDER": "smtp",
            "SMTP_HOST": "smtp.example.com",
            "SMTP_PASSWORD": "secret",
            "MAIL_INBOUND_PROVIDER": "imap",
            "IMAP_HOST": "imap.example.com",
            "IMAP_PASSWORD": "secret",
        }
    )
    assert errors == []


def test_live_resend_complete_is_ok() -> None:
    errors = cv._email_combination_errors(
        {
            "MAIL_MODE": "live",
            "MAIL_PROVIDER": "resend",
            "RESEND_API_KEY": "re_key",
            "RESEND_FROM": "hr@example.com",
            "MAIL_INBOUND_PROVIDER": "resend",
            "RESEND_WEBHOOK_SECRET": "whsec",
        }
    )
    assert errors == []


@pytest.mark.parametrize("mode", ["mock", "off"])
def test_non_live_modes_do_not_require_dependencies(mode: str) -> None:
    """mock/off 下残留的通道配置无害，不应阻断切档。"""
    assert cv._email_combination_errors({"MAIL_MODE": mode}) == []


def test_collect_email_enforces_combination_when_live() -> None:
    """JSON API 走 collect('email')：live + 缺 Resend 依赖应在保存前报错。"""
    settings = Settings(
        _env_file=None,
        mail_mode="live",
        mail_provider="smtp",
        smtp_host="",
        smtp_password="",
        imap_host="",
        imap_password="",
        resend_api_key="",
        resend_from="",
        resend_webhook_secret="",
    )
    _, errors, _ = cv.collect("email", {"MAIL_PROVIDER": "resend"}, settings)
    assert any("Resend" in msg for msg in errors)


def test_collect_email_mock_mode_passes() -> None:
    settings = Settings(_env_file=None, mail_mode="mock")
    _, errors, _ = cv.collect("email", {"MAIL_PROVIDER": "resend"}, settings)
    assert errors == []