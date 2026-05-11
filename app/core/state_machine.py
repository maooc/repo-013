from typing import Dict, FrozenSet, List

from app.models.after_sale import AfterSaleStatus


STATE_TRANSITIONS: Dict[str, FrozenSet[str]] = {
    AfterSaleStatus.REQUESTED: frozenset([
        AfterSaleStatus.APPROVED,
        AfterSaleStatus.REJECTED,
        AfterSaleStatus.CLOSED,
    ]),
    AfterSaleStatus.APPROVED: frozenset([
        AfterSaleStatus.WAITING_RETURN,
        AfterSaleStatus.CLOSED,
    ]),
    AfterSaleStatus.WAITING_RETURN: frozenset([
        AfterSaleStatus.RECEIVED,
        AfterSaleStatus.REJECTED,
    ]),
    AfterSaleStatus.RECEIVED: frozenset([
        AfterSaleStatus.REFUNDED,
        AfterSaleStatus.CLOSED,
    ]),
    AfterSaleStatus.REFUNDED: frozenset([]),
    AfterSaleStatus.REJECTED: frozenset([]),
    AfterSaleStatus.CLOSED: frozenset([]),
}


def can_transition(from_status: str, to_status: str) -> bool:
    allowed_transitions = STATE_TRANSITIONS.get(from_status, frozenset())
    return to_status in allowed_transitions


def get_valid_transitions(status: str) -> List[str]:
    return list(STATE_TRANSITIONS.get(status, frozenset()))


class InvalidStateTransitionError(Exception):
    def __init__(self, from_status: str, to_status: str, detail: str = None):
        self.from_status = from_status
        self.to_status = to_status
        self.detail = detail
        valid = get_valid_transitions(from_status)
        valid_str = ", ".join(valid) if valid else "无"
        msg = f"无法从状态 {from_status} 跳转到 {to_status}。有效状态: {valid_str}"
        if detail:
            msg = f"{detail}: {msg}"
        super().__init__(msg)


def validate_transition(from_status: str, to_status: str, detail: str = None) -> None:
    if not can_transition(from_status, to_status):
        raise InvalidStateTransitionError(from_status, to_status, detail)
