"""``service/config_validate.coerce()`` 的单元测试。

覆盖 4 类输入：
1. 合法枚举；
2. 非法枚举（断言错误信息里包含收到的值）；
3. 整数越界（minimum / maximum）；
4. 空字符串（按不同 kind 分别覆盖：int 报「不能为空」、enum 收到空值、text 原样返回）。

对所有异常都用 ``pytest.raises(FieldError)`` 断言具体消息内容，而不只断言异常类型。
"""

from __future__ import annotations

import pytest

from service.config_validate import Field, FieldError, coerce


def _enum_field() -> Field:
    # 使用 key/label/kind/choices，不依赖任何具体业务字段，保证测试独立性
    return Field(key="MAIL_MODE", label="邮件模式", kind="enum", choices=("live", "mock", "off"))


def _int_field() -> Field:
    return Field(key="SMTP_PORT", label="SMTP 端口", kind="int", minimum=1, maximum=65535)


# --------------------------------------------------------------------------- #
# 1. 合法枚举
# --------------------------------------------------------------------------- #
@pytest.mark.parametrize("value", ["live", "mock", "off"])
def test_coerce_valid_enum_returns_value(value: str) -> None:
    assert coerce(_enum_field(), value) == value


def test_coerce_valid_enum_normalizes_surrounding_space() -> None:
    """前后空白（含全角空格）应被归一后返回合法值。"""
    assert coerce(_enum_field(), " live\u3000") == "live"


# --------------------------------------------------------------------------- #
# 2. 非法枚举（错误信息必须包含收到的值）
# --------------------------------------------------------------------------- #
def test_coerce_invalid_enum_message_contains_received_value() -> None:
    with pytest.raises(FieldError) as exc:
        coerce(_enum_field(), "bogus")
    msg = str(exc.value)
    assert "bogus" in msg
    assert "收到「bogus」" in msg


def test_coerce_invalid_enum_message_lists_allowed_choices() -> None:
    with pytest.raises(FieldError) as exc:
        coerce(_enum_field(), "x")
    msg = str(exc.value)
    assert "live" in msg and "mock" in msg and "off" in msg


# --------------------------------------------------------------------------- #
# 3. 整数越界（minimum / maximum）
# --------------------------------------------------------------------------- #
def test_coerce_int_below_minimum() -> None:
    with pytest.raises(FieldError) as exc:
        coerce(_int_field(), "0")
    assert "不能小于 1" in str(exc.value)


def test_coerce_int_above_maximum() -> None:
    with pytest.raises(FieldError) as exc:
        coerce(_int_field(), "70000")
    assert "不能大于 65535" in str(exc.value)


def test_coerce_int_at_boundaries_is_accepted() -> None:
    assert coerce(_int_field(), "1") == "1"
    assert coerce(_int_field(), "65535") == "65535"


def test_coerce_int_within_range_returns_string() -> None:
    assert coerce(_int_field(), "443") == "443"


def test_coerce_int_non_numeric_message_contains_value() -> None:
    with pytest.raises(FieldError) as exc:
        coerce(_int_field(), "abc")
    assert "abc" in str(exc.value)


# --------------------------------------------------------------------------- #
# 4. 空字符串
# --------------------------------------------------------------------------- #
def test_coerce_int_empty_string() -> None:
    with pytest.raises(FieldError) as exc:
        coerce(_int_field(), "")
    assert "不能为空" in str(exc.value)


def test_coerce_enum_empty_string_reports_empty_received() -> None:
    with pytest.raises(FieldError) as exc:
        coerce(_enum_field(), "")
    assert "收到「」" in str(exc.value)


def test_coerce_text_empty_string_returns_empty() -> None:
    """text 字段空字符串不是错误：原样返回空串。"""
    field = Field(key="NOTE", label="备注", kind="text")
    assert coerce(field, "") == ""