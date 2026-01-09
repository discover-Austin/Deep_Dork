"""
Base module interface for all intelligence modules
"""
from abc import ABC, abstractmethod
from enum import Enum
from typing import AsyncIterator, Callable, Optional, Dict, Any, List
from dataclasses import dataclass, field, asdict
from datetime import datetime
import json


class ModuleStatus(Enum):
    """Module execution status"""
    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    STOPPED = "stopped"
    ERROR = "error"


class SeverityLevel(Enum):
    """Finding severity levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


@dataclass
class Finding:
    """Represents a single intelligence finding"""
    type: str  # subdomain, port, secret, email, etc.
    target: str  # Original target
    value: str  # The actual finding (subdomain name, IP, etc.)
    source: str  # Which module/source found it
    severity: str  # critical, high, medium, low, info
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    id: Optional[int] = None
    scan_id: Optional[int] = None
    false_positive: bool = False
    notes: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return asdict(self)

    def to_json(self) -> str:
        """Convert to JSON string"""
        return json.dumps(self.to_dict(), indent=2)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Finding':
        """Create Finding from dictionary"""
        return cls(**data)


@dataclass
class ModuleProgress:
    """Real-time progress information for a module"""
    module_name: str
    status: ModuleStatus
    current: int = 0
    total: int = 0
    message: str = ""
    findings_count: int = 0
    errors_count: int = 0
    started_at: Optional[str] = None
    completed_at: Optional[str] = None

    @property
    def progress_percent(self) -> float:
        """Calculate progress percentage"""
        if self.total == 0:
            return 0.0
        return (self.current / self.total) * 100.0


class IIntelligenceModule(ABC):
    """
    Base interface for all intelligence gathering modules.
    Each module must implement this interface.
    """

    def __init__(self):
        self.config: Dict[str, Any] = {}
        self.status = ModuleStatus.IDLE
        self.stop_flag = False
        self.progress = ModuleProgress(
            module_name=self.__class__.__name__,
            status=ModuleStatus.IDLE
        )

    @property
    @abstractmethod
    def name(self) -> str:
        """Module display name"""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """Module description"""
        pass

    @property
    @abstractmethod
    def category(self) -> str:
        """Module category"""
        pass

    @abstractmethod
    def configure(self, config: Dict[str, Any]) -> bool:
        """
        Configure the module with settings

        Args:
            config: Configuration dictionary

        Returns:
            True if configuration is valid, False otherwise
        """
        pass

    @abstractmethod
    async def run(self, target: str, callback: Optional[Callable] = None) -> AsyncIterator[Finding]:
        """
        Execute the module against a target

        Args:
            target: Target to investigate (domain, IP, company, etc.)
            callback: Optional callback function for real-time updates

        Yields:
            Finding objects as they are discovered
        """
        pass

    @abstractmethod
    def stop(self) -> None:
        """Stop the module execution"""
        pass

    def get_status(self) -> ModuleStatus:
        """Get current module status"""
        return self.status

    def get_progress(self) -> ModuleProgress:
        """Get current progress information"""
        return self.progress

    def validate_config(self) -> List[str]:
        """
        Validate module configuration

        Returns:
            List of validation error messages (empty if valid)
        """
        return []

    def get_required_config(self) -> List[str]:
        """
        Get list of required configuration keys

        Returns:
            List of required config key names
        """
        return []

    def get_config_schema(self) -> Dict[str, Any]:
        """
        Get configuration schema for this module

        Returns:
            Dictionary describing configuration options
        """
        return {
            "name": self.name,
            "description": self.description,
            "category": self.category,
            "required": self.get_required_config(),
            "options": {}
        }


@dataclass
class Relationship:
    """Represents a relationship between two findings"""
    finding_id_1: int
    finding_id_2: int
    relationship_type: str  # subdomain_of, resolves_to, same_cert, etc.
    confidence: float  # 0.0 to 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    id: Optional[int] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return asdict(self)


@dataclass
class Target:
    """Represents a scan target"""
    target: str
    type: str  # domain, ip, company, person, url
    project_id: Optional[int] = None
    id: Optional[int] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return asdict(self)


@dataclass
class Scan:
    """Represents a scan session"""
    target_id: int
    started_at: str = field(default_factory=lambda: datetime.now().isoformat())
    completed_at: Optional[str] = None
    status: str = "running"
    enabled_modules: List[str] = field(default_factory=list)
    id: Optional[int] = None
    findings_count: int = 0

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return asdict(self)


@dataclass
class Project:
    """Represents a project containing multiple targets"""
    name: str
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    description: str = ""
    id: Optional[int] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return asdict(self)
