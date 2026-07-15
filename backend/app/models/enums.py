from enum import Enum


class StrategicPeriodStatus(str, Enum):
    DRAFT = "DRAFT"
    ACTIVE = "ACTIVE"
    CLOSED = "CLOSED"


class UserRole(str, Enum):
    QUALITY = "QUALITY"
    LEADER = "LEADER"
    MANAGEMENT = "MANAGEMENT"


class FollowupPeriodStatus(str, Enum):
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    OVERDUE = "OVERDUE"


class FollowupSubmissionStatus(str, Enum):
    DRAFT = "DRAFT"
    SUBMITTED = "SUBMITTED"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class IndicatorResultStatus(str, Enum):
    SUCCESS = "SUCCESS"
    WARNING = "WARNING"
    DANGER = "DANGER"


class IndicatorTargetDirection(str, Enum):
    GREATER_IS_BETTER = "GREATER_IS_BETTER"
    LESS_IS_BETTER = "LESS_IS_BETTER"
    EQUAL_TO_TARGET = "EQUAL_TO_TARGET"


class ResourceStatus(str, Enum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"


class ResourceGapStatus(str, Enum):
    OPEN = "OPEN"
    IN_REVIEW = "IN_REVIEW"
    ACTION_REQUIRED = "ACTION_REQUIRED"
    RESOLVED = "RESOLVED"
    CLOSED = "CLOSED"


class ResourceGapPriority(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class StrategicActionStatus(str, Enum):
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"
    OVERDUE = "OVERDUE"


class StrategicActionOriginType(str, Enum):
    KEY_RESULT = "KEY_RESULT"
    GAP = "GAP"


class StrategicActionPriority(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class AlertType(str, Enum):
    FOLLOWUP_OVERDUE = "FOLLOWUP_OVERDUE"
    FOLLOWUP_PENDING = "FOLLOWUP_PENDING"
    INDICATOR_EXPIRED = "INDICATOR_EXPIRED"
    TARGET_NOT_MET = "TARGET_NOT_MET"
    STRATEGIC_ACTION_OVERDUE = "STRATEGIC_ACTION_OVERDUE"
    GAP_WITHOUT_ACTION = "GAP_WITHOUT_ACTION"


class AlertStatus(str, Enum):
    OPEN = "OPEN"
    IN_REVIEW = "IN_REVIEW"
    RESOLVED = "RESOLVED"
    DISMISSED = "DISMISSED"


class AlertSeverity(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class AuditAction(str, Enum):
    CREATE = "CREATE"
    UPDATE = "UPDATE"
    DELETE = "DELETE"
    STATUS_CHANGE = "STATUS_CHANGE"
    FORMULA_CHANGE = "FORMULA_CHANGE"
    TARGET_CHANGE = "TARGET_CHANGE"
    FOLLOWUP_SUBMISSION = "FOLLOWUP_SUBMISSION"
    ALERT_RESOLVED = "ALERT_RESOLVED"
