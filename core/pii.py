"""LLM 调用前的 PII 脱敏（对应产品文档 G-06）。

简历属于个人信息。规则抽取和筛选打分都会把简历文本拼进提示词发给外部模型，
所以「调用前脱敏」必须发生在**发送边界**（``LLMClient``），而不是散落在各个
调用点——漏掉一处就等于没做。

这里只做确定性的文本替换，不依赖模型：
- 身份证号 → ``[身份证]``
- 邮箱 → ``[邮箱]``
- 手机号 / 座机 → ``[手机号]`` / ``[电话]``
- 住址（省市区 + 街道/路/号）→ ``[住址]``

脱敏后的文本仍然足够做「技能、经验、项目」判断；姓名、学历、院校等
非直接联系方式保留，否则抽取和语义打分都会失真。
"""

from __future__ import annotations

import re
from typing import Pattern

#: 顺序不能乱：身份证里有一串数字，先挡住它，否则会被手机号/座机的规则切碎。
#:
#: 2026-12-12 安全加固（OWASP API 审查）：
#: - 身份证支持空格/连字符分隔（``110101 1990 0101 1234``）与全角 Ｘ；
#:   去掉裸 ``\d{15}`` 分支——它会误匹配银行卡/订单号，且 15 位老身份证已绝迹。
#: - 手机号支持 ``138 0000 1111`` / ``138-0000-1111`` / ``(86)13800001111`` 等分隔与括号格式。
#: - 座机支持 ``(010)12345678`` / ``010-1234 5678`` 等括号区号与多段分隔。
#: - 住址特征词扩充：园区/新区/开发区/座/层/室/栋/单元/广场/中心，覆盖「科技园区」「A座42层」；
#:   补英文地址分支；对「大学/学院/医院/公司/集团」做负向断言，避免误伤机构名。
#: - 邮箱本地部分限长 64、域限长 253（RFC 5321），防超长串 ReDoS。
_RULES: tuple[tuple[str, Pattern[str], str], ...] = (
    (
        "id_card",
        re.compile(
            r"(?<!\d)"
            r"\d{6}[\s\-]?\d{4}[\s\-]?\d{2}[\s\-]?\d{2}[\s\-]?\d{3}[\dXxＸｘ]"
            r"(?!\d)"
        ),
        "[身份证]",
    ),
    (
        "email",
        re.compile(r"[A-Za-z0-9._%+\-]{1,64}@[A-Za-z0-9.\-]{1,253}\.[A-Za-z]{2,}"),
        "[邮箱]",
    ),
    (
        "phone",
        re.compile(
            r"(?<!\d)(?:\+?86[\s\-]?|\(\s*86\s*\)[\s\-]?)?"
            r"1[3-9]\d[\s\-]?\d{4}[\s\-]?\d{4}(?!\d)"
        ),
        "[手机号]",
    ),
    (
        "landline",
        re.compile(
            r"(?<!\d)(?:\(\s*)?0\d{2,3}(?:\s*\))?"
            r"[\s\-]?\d{3,4}[\s\-]?\d{3,4}(?!\d)"
        ),
        "[电话]",
    ),
    (
        # 中文住址：两级结构 + 扩充特征词，对机构后缀做负向断言避免误伤。
        "address",
        re.compile(
            r"[\u4e00-\u9fa5]{2,12}(?:省|自治区|市|区|县|镇|乡|街道)"
            r"(?![\u4e00-\u9fa5]{0,6}(?:大学|学院|医院|公司|集团|银行))"
            r"[\u4e00-\u9fa5A-Za-z0-9\-]{0,30}"
            r"(?:路|街|道|巷|弄|号|小区|大厦|公寓|园区|新区|开发区|商务区|"
            r"科技园|工业园|产业园|创业园|软件园|"
            r"栋|座|单元|楼|室|层|广场|中心)"
            r"[\u4e00-\u9fa5A-Za-z0-9\-]{0,30}"
        ),
        "[住址]",
    ),
    (
        # 英文住址：Road/St/Ave/Blvd/Lane/District + No.xxx
        "address_en",
        re.compile(
            r"(?i)[A-Za-z][A-Za-z\s\.,\-]{6,80}\b"
            r"(?:Road|St(?:reet)?|Ave(?:nue)?|Blvd|Lane|District|No\.\s?\d+)"
            r"[A-Za-z0-9\s\.,\-]{0,40}"
        ),
        "[住址]",
    ),
)


def redact_pii_with_stats(text: str) -> tuple[str, dict[str, int]]:
    """脱敏并返回每类命中的次数（日志里只留计数，不留原值）。"""
    if not text:
        return text, {}
    stats: dict[str, int] = {}
    cleaned = text
    for name, pattern, label in _RULES:
        cleaned, count = pattern.subn(label, cleaned)
        if count:
            stats[name] = count
    return cleaned, stats


def redact_pii(text: str) -> str:
    """只返回脱敏后的文本。"""
    return redact_pii_with_stats(text)[0]


def contains_pii(text: str) -> bool:
    """是否仍含有未被脱敏的 PII（测试与告警自检用）。"""
    if not text:
        return False
    return any(pattern.search(text) for _, pattern, _ in _RULES)


__all__ = ["contains_pii", "redact_pii", "redact_pii_with_stats"]
