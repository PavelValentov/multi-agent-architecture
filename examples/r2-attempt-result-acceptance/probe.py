from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Dict, Optional, Tuple


class TaskStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    CANCELLED = "cancelled"
    REVIEW = "review"


@dataclass(frozen=True)
class ExecutionConditions:
    arguments_digest: str
    recipient: str
    contract_version: str

    def binding(self) -> str:
        """Deterministic unambiguous binding for this dependency-free probe."""
        parts = (
            self.arguments_digest,
            self.recipient,
            self.contract_version,
        )
        return "|".join(f"{len(part)}:{part}" for part in parts)


@dataclass
class AuthorityState:
    authority_id: str
    principal_id: str
    revision: int
    expires_at_ms: int
    revoked: bool = False


@dataclass
class TaskState:
    task_id: str
    status: TaskStatus
    revision: int
    conditions: ExecutionConditions
    active_attempt_id: Optional[str] = None


@dataclass
class AttemptState:
    attempt_id: str
    task_id: str
    task_revision: int
    authority_id: str
    authority_revision: int
    principal_id: str
    conditions: ExecutionConditions
    active: bool = True


@dataclass(frozen=True)
class ResultEnvelope:
    result_id: str
    task_id: str
    attempt_id: str
    task_revision: int
    authority_id: str
    authority_revision: int
    principal_id: str
    conditions: ExecutionConditions
    payload_digest: str


@dataclass(frozen=True)
class AcceptancePermit:
    result_id: str
    task_id: str
    attempt_id: str
    task_revision: int
    authority_id: str
    authority_revision: int
    principal_id: str
    conditions_binding: str
    payload_digest: str
    checked_at_ms: int

    @classmethod
    def from_envelope(
        cls, envelope: ResultEnvelope, checked_at_ms: int
    ) -> "AcceptancePermit":
        return cls(
            result_id=envelope.result_id,
            task_id=envelope.task_id,
            attempt_id=envelope.attempt_id,
            task_revision=envelope.task_revision,
            authority_id=envelope.authority_id,
            authority_revision=envelope.authority_revision,
            principal_id=envelope.principal_id,
            conditions_binding=envelope.conditions.binding(),
            payload_digest=envelope.payload_digest,
            checked_at_ms=checked_at_ms,
        )

    def matches(self, envelope: ResultEnvelope) -> bool:
        return (
            self.result_id == envelope.result_id
            and self.task_id == envelope.task_id
            and self.attempt_id == envelope.attempt_id
            and self.task_revision == envelope.task_revision
            and self.authority_id == envelope.authority_id
            and self.authority_revision == envelope.authority_revision
            and self.principal_id == envelope.principal_id
            and self.conditions_binding == envelope.conditions.binding()
            and self.payload_digest == envelope.payload_digest
        )


@dataclass(frozen=True)
class ResultReceipt:
    result_id: str
    task_id: str
    attempt_id: str
    payload_digest: str
    accepted_task_revision: int
    resulting_task_revision: int
    accepted_at_ms: int


class RejectReason(str, Enum):
    UNKNOWN_TASK = "unknown_task"
    TASK_NOT_ACCEPTING_RESULTS = "task_not_accepting_results"
    ATTEMPT_MISMATCH = "attempt_mismatch"
    UNKNOWN_ATTEMPT = "unknown_attempt"
    ATTEMPT_SUPERSEDED = "attempt_superseded"
    TASK_REVISION_MISMATCH = "task_revision_mismatch"
    UNKNOWN_AUTHORITY = "unknown_authority"
    AUTHORITY_MISMATCH = "authority_mismatch"
    AUTHORITY_REVISION_MISMATCH = "authority_revision_mismatch"
    AUTHORITY_REVOKED = "authority_revoked"
    AUTHORITY_EXPIRED = "authority_expired"
    PRINCIPAL_MISMATCH = "principal_mismatch"
    CONDITIONS_CHANGED = "conditions_changed"
    PERMIT_MISMATCH = "permit_mismatch"
    CONFLICTING_RESULT_ID = "conflicting_result_id"


class Rejected(RuntimeError):
    def __init__(self, reason: RejectReason):
        super().__init__(reason.value)
        self.reason = reason


class SetupError(RuntimeError):
    pass


AcceptanceOutcome = Tuple[str, ResultReceipt]


class AcceptanceStore:
    """Reference state machine for an atomic task/attempt/result boundary."""

    def __init__(self) -> None:
        self.authorities: Dict[str, AuthorityState] = {}
        self.tasks: Dict[str, TaskState] = {}
        self.attempts: Dict[str, AttemptState] = {}
        self.receipts: Dict[str, ResultReceipt] = {}

    def register_authority(
        self,
        authority_id: str,
        principal_id: str,
        revision: int,
        expires_at_ms: int,
    ) -> None:
        self.authorities[authority_id] = AuthorityState(
            authority_id=authority_id,
            principal_id=principal_id,
            revision=revision,
            expires_at_ms=expires_at_ms,
        )

    def rotate_authority(self, authority_id: str, new_revision: int) -> None:
        authority = self.authorities.get(authority_id)
        if authority is None:
            raise SetupError("unknown authority")
        if new_revision <= authority.revision:
            raise SetupError("authority revision must increase")
        authority.revision = new_revision

    def revoke_authority(self, authority_id: str) -> None:
        authority = self.authorities.get(authority_id)
        if authority is None:
            raise SetupError("unknown authority")
        authority.revoked = True

    def register_task(
        self,
        task_id: str,
        revision: int,
        conditions: ExecutionConditions,
    ) -> None:
        self.tasks[task_id] = TaskState(
            task_id=task_id,
            status=TaskStatus.QUEUED,
            revision=revision,
            conditions=conditions,
        )

    def start_attempt(
        self,
        task_id: str,
        attempt_id: str,
        authority_id: str,
        authority_revision: int,
        principal_id: str,
    ) -> None:
        if attempt_id in self.attempts:
            raise SetupError("duplicate attempt")
        task = self.tasks.get(task_id)
        authority = self.authorities.get(authority_id)
        if task is None:
            raise SetupError("unknown task")
        if authority is None:
            raise SetupError("unknown authority")
        if task.status is not TaskStatus.QUEUED or task.active_attempt_id is not None:
            raise SetupError("task is not startable")
        if authority.revoked:
            raise SetupError("authority revoked")
        if authority.revision != authority_revision:
            raise SetupError("authority revision mismatch")
        if authority.principal_id != principal_id:
            raise SetupError("principal mismatch")

        self.attempts[attempt_id] = AttemptState(
            attempt_id=attempt_id,
            task_id=task_id,
            task_revision=task.revision,
            authority_id=authority_id,
            authority_revision=authority_revision,
            principal_id=principal_id,
            conditions=task.conditions,
        )
        task.status = TaskStatus.RUNNING
        task.active_attempt_id = attempt_id

    def cancel_task(self, task_id: str) -> None:
        task = self._task(task_id)
        if task.active_attempt_id is not None:
            attempt = self.attempts.get(task.active_attempt_id)
            if attempt is not None:
                attempt.active = False
        task.status = TaskStatus.CANCELLED
        task.revision += 1
        task.active_attempt_id = None

    def reopen_task(self, task_id: str) -> None:
        task = self._task(task_id)
        if task.status is not TaskStatus.CANCELLED:
            raise SetupError("only a cancelled task may be reopened")
        task.status = TaskStatus.QUEUED
        task.revision += 1
        task.active_attempt_id = None

    def change_conditions(
        self, task_id: str, conditions: ExecutionConditions
    ) -> None:
        task = self._task(task_id)
        if task.active_attempt_id is not None:
            attempt = self.attempts.get(task.active_attempt_id)
            if attempt is not None:
                attempt.active = False
        task.conditions = conditions
        task.revision += 1
        task.status = TaskStatus.QUEUED
        task.active_attempt_id = None

    def preflight_result(
        self, envelope: ResultEnvelope, now_ms: int
    ) -> AcceptancePermit:
        self._validate_current(envelope, now_ms)
        return AcceptancePermit.from_envelope(envelope, now_ms)

    def accept_result_atomic(
        self, envelope: ResultEnvelope, now_ms: int
    ) -> AcceptanceOutcome:
        replay = self._existing_receipt(envelope)
        if replay is not None:
            return replay
        permit = self.preflight_result(envelope, now_ms)
        return self.commit_result(permit, envelope, now_ms)

    def commit_result(
        self,
        permit: AcceptancePermit,
        envelope: ResultEnvelope,
        now_ms: int,
    ) -> AcceptanceOutcome:
        if not permit.matches(envelope):
            raise Rejected(RejectReason.PERMIT_MISMATCH)

        replay = self._existing_receipt(envelope)
        if replay is not None:
            return replay

        # Every mutable binding is checked again at the actual effect boundary.
        self._validate_current(envelope, now_ms)

        task = self._task(envelope.task_id)
        accepted_revision = task.revision
        task.status = TaskStatus.REVIEW
        task.revision += 1
        task.active_attempt_id = None
        self.attempts[envelope.attempt_id].active = False

        receipt = ResultReceipt(
            result_id=envelope.result_id,
            task_id=envelope.task_id,
            attempt_id=envelope.attempt_id,
            payload_digest=envelope.payload_digest,
            accepted_task_revision=accepted_revision,
            resulting_task_revision=task.revision,
            accepted_at_ms=now_ms,
        )
        self.receipts[envelope.result_id] = receipt
        return ("accepted", receipt)

    def _existing_receipt(
        self, envelope: ResultEnvelope
    ) -> Optional[AcceptanceOutcome]:
        receipt = self.receipts.get(envelope.result_id)
        if receipt is None:
            return None
        if (
            receipt.task_id == envelope.task_id
            and receipt.attempt_id == envelope.attempt_id
            and receipt.payload_digest == envelope.payload_digest
            and receipt.accepted_task_revision == envelope.task_revision
        ):
            return ("duplicate", receipt)
        raise Rejected(RejectReason.CONFLICTING_RESULT_ID)

    def _validate_current(self, envelope: ResultEnvelope, now_ms: int) -> None:
        task = self.tasks.get(envelope.task_id)
        if task is None:
            raise Rejected(RejectReason.UNKNOWN_TASK)
        if task.status is not TaskStatus.RUNNING:
            raise Rejected(RejectReason.TASK_NOT_ACCEPTING_RESULTS)
        if task.active_attempt_id != envelope.attempt_id:
            raise Rejected(RejectReason.ATTEMPT_MISMATCH)
        if task.revision != envelope.task_revision:
            raise Rejected(RejectReason.TASK_REVISION_MISMATCH)
        if task.conditions != envelope.conditions:
            raise Rejected(RejectReason.CONDITIONS_CHANGED)

        attempt = self.attempts.get(envelope.attempt_id)
        if attempt is None:
            raise Rejected(RejectReason.UNKNOWN_ATTEMPT)
        if not attempt.active:
            raise Rejected(RejectReason.ATTEMPT_SUPERSEDED)
        if attempt.task_id != envelope.task_id:
            raise Rejected(RejectReason.ATTEMPT_MISMATCH)
        if attempt.task_revision != envelope.task_revision:
            raise Rejected(RejectReason.TASK_REVISION_MISMATCH)
        if attempt.authority_id != envelope.authority_id:
            raise Rejected(RejectReason.AUTHORITY_MISMATCH)
        if attempt.authority_revision != envelope.authority_revision:
            raise Rejected(RejectReason.AUTHORITY_REVISION_MISMATCH)
        if attempt.principal_id != envelope.principal_id:
            raise Rejected(RejectReason.PRINCIPAL_MISMATCH)
        if attempt.conditions != envelope.conditions:
            raise Rejected(RejectReason.CONDITIONS_CHANGED)

        authority = self.authorities.get(envelope.authority_id)
        if authority is None:
            raise Rejected(RejectReason.UNKNOWN_AUTHORITY)
        if authority.revision != envelope.authority_revision:
            raise Rejected(RejectReason.AUTHORITY_REVISION_MISMATCH)
        if authority.revoked:
            raise Rejected(RejectReason.AUTHORITY_REVOKED)
        if now_ms >= authority.expires_at_ms:
            raise Rejected(RejectReason.AUTHORITY_EXPIRED)
        if authority.principal_id != envelope.principal_id:
            raise Rejected(RejectReason.PRINCIPAL_MISMATCH)

    def _task(self, task_id: str) -> TaskState:
        task = self.tasks.get(task_id)
        if task is None:
            raise SetupError("unknown task")
        return task


def legacy_attempt_only_accepts(
    task_status: TaskStatus, attempt_running: bool
) -> bool:
    """Models a split plane that checks only the execution aggregate."""
    del task_status
    return attempt_running


def unified_task_attempt_accepts(
    task_status: TaskStatus, attempt_running: bool
) -> bool:
    """Required invariant at the same transaction/effect boundary."""
    return task_status is TaskStatus.RUNNING and attempt_running
