from dataclasses import dataclass, asdict
from typing import Literal


@dataclass
class SystemOutput:
    explanation: str

    def to_dict(self):
        return asdict(self)


@dataclass
class JudgeOutput:
    grade: Literal["GOOD", "PARTIAL", "BAD"]
    reason: str

    def to_dict(self):
        return asdict(self)


VALID_GRADES = {"GOOD", "PARTIAL", "BAD"}


def validate_system_output(data: dict) -> bool:
    if not isinstance(data, dict):
        return False

    if set(data.keys()) != {"explanation"}:
        return False

    if not isinstance(data["explanation"], str):
        return False

    if not data["explanation"].strip():
        return False

    return True


def validate_judge_output(data: dict) -> bool:
    if not isinstance(data, dict):
        return False

    if set(data.keys()) != {"grade", "reason"}:
        return False

    if data["grade"] not in VALID_GRADES:
        return False

    if not isinstance(data["reason"], str):
        return False

    if not data["reason"].strip():
        return False

    return True