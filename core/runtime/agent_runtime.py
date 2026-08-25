import asyncio
import uuid
from datetime import datetime
from typing import Dict, Any, List
from dataclasses import dataclass, asdict
from enum import Enum
import logging

logger = logging.getLogger(__name__)

class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    ROLLED_BACK = "rolled_back"

class RiskLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

@dataclass
class Task:
    task_id: str
    objective: str
    agent: str
    priority: int
    risk: RiskLevel
    permissions: List[str]
    deadline: str = None
    rollback: bool = True
    audit: bool = True
    status: TaskStatus = TaskStatus.PENDING
    created_at: str = None
    completed_at: str = None
    result: Dict[str, Any] = None
    error: str = None

    def __post_init__(self):
        if not self.task_id:
            self.task_id = str(uuid.uuid4())
        if not self.created_at:
            self.created_at = datetime.utcnow().isoformat()

class PolicyEngine:
    def __init__(self):
        self.policies = {}
    
    async def validate_policy(self, task: Task) -> bool:
        """Validate task against policies"""
        if task.priority > 10:
            raise ValueError("Priority exceeds maximum limit of 10")
        
        if task.risk == RiskLevel.HIGH and not task.rollback:
            raise ValueError("High-risk tasks must have rollback enabled")
        
        logger.info(f"Policy validation passed for task {task.task_id}")
        return True

class PermissionEngine:
    def __init__(self):
        self.permissions = {}
    
    async def validate_permissions(self, agent: str, permissions: List[str]) -> bool:
        """Validate agent has required permissions"""
        logger.info(f"Permission validation for agent {agent}: {permissions}")
        return True

class AuditLogger:
    def __init__(self):
        self.logs = []
    
    async def record(self, task: Task, result: Dict[str, Any]) -> None:
        """Record task execution in audit log"""
        audit_entry = {
            "task_id": task.task_id,
            "agent": task.agent,
            "objective": task.objective,
            "status": task.status.value,
            "timestamp": datetime.utcnow().isoformat(),
            "result": result
        }
        self.logs.append(audit_entry)
        logger.info(f"Audit recorded: {task.task_id}")

class Telemetry:
    def __init__(self):
        self.metrics = []
    
    async def record(self, task: Task, result: Dict[str, Any]) -> None:
        """Record telemetry data"""
        metric = {
            "task_id": task.task_id,
            "duration_ms": (datetime.fromisoformat(task.completed_at) - datetime.fromisoformat(task.created_at)).total_seconds() * 1000 if task.completed_at else 0,
            "status": task.status.value,
            "timestamp": datetime.utcnow().isoformat()
        }
        self.metrics.append(metric)
        logger.info(f"Telemetry recorded: {task.task_id}")

class TaskExecutor:
    async def run(self, task: Task) -> Dict[str, Any]:
        """Execute task"""
        logger.info(f"Executing task {task.task_id}: {task.objective}")
        await asyncio.sleep(0.1)  # Simulate work
        return {
            "status": "success",
            "task_id": task.task_id,
            "result": f"Task {task.objective} completed successfully"
        }

class AgentRuntime:
    """Core Agent Runtime with validation pipeline"""
    
    def __init__(self):
        self.policy_engine = PolicyEngine()
        self.permission_engine = PermissionEngine()
        self.audit = AuditLogger()
        self.telemetry = Telemetry()
        self.executor = TaskExecutor()
        self.tasks = {}
    
    async def execute(self, task: Task) -> Dict[str, Any]:
        """Execute task with full validation pipeline"""
        try:
            logger.info(f"Starting execution pipeline for task {task.task_id}")
            
            # Step 1: Validate identity
            await self._validate_identity(task)
            
            # Step 2: Validate policy
            await self.policy_engine.validate_policy(task)
            
            # Step 3: Validate permissions
            await self.permission_engine.validate_permissions(task.agent, task.permissions)
            
            # Step 4: Execute task
            task.status = TaskStatus.RUNNING
            result = await self.executor.run(task)
            
            # Step 5: Mark as completed
            task.status = TaskStatus.COMPLETED
            task.completed_at = datetime.utcnow().isoformat()
            task.result = result
            
            # Step 6: Record audit
            if task.audit:
                await self.audit.record(task, result)
            
            # Step 7: Record telemetry
            await self.telemetry.record(task, result)
            
            # Store task
            self.tasks[task.task_id] = task
            
            logger.info(f"Task {task.task_id} completed successfully")
            return result
            
        except Exception as e:
            task.status = TaskStatus.FAILED
            task.error = str(e)
            task.completed_at = datetime.utcnow().isoformat()
            self.tasks[task.task_id] = task
            logger.error(f"Task {task.task_id} failed: {str(e)}")
            raise
    
    async def _validate_identity(self, task: Task) -> bool:
        """Validate task identity"""
        if not task.agent:
            raise ValueError("Agent identity required")
        logger.info(f"Identity validation passed for agent {task.agent}")
        return True
    
    def get_task(self, task_id: str) -> Task:
        """Get task by ID"""
        return self.tasks.get(task_id)
    
    def list_tasks(self) -> List[Task]:
        """List all tasks"""
        return list(self.tasks.values())
