"""
Human-in-the-Loop (HITL) configuration and utilities.
"""

from typing import Any, Dict, List, Optional, Callable, Literal
from dataclasses import dataclass, field

from agentic.exceptions import ValidationError


@dataclass
class HITLConfig:
    """
    Human-in-the-Loop configuration for agents
    
    HITL allows agents to pause execution and wait for human approval
    or input before continuing. This is essential for sensitive operations
    like deleting data, sending emails, or making financial transactions.
    
    Examples:
        Basic HITL for specific tools:
        >>> hitl = HITLConfig(
        ...     enabled=True,
        ...     approval_required=["delete_file", "send_email"]
        ... )
        
        HITL with timeout and fallback:
        >>> hitl = HITLConfig(
        ...     enabled=True,
        ...     approval_required=["send_email"],
        ...     timeout=300,  # 5 minutes
        ...     fallback="auto_reject"
        ... )
        
        HITL with custom handler:
        >>> def my_approval_handler(state):
        ...     # Custom approval logic
        ...     return state
        
        >>> hitl = HITLConfig(
        ...     enabled=True,
        ...     always_review=True,
        ...     custom_handler=my_approval_handler
        ... )
        
        HITL with notifications:
        >>> def notify_user(message):
        ...     print(f"Notification: {message}")
        
        >>> hitl = HITLConfig(
        ...     enabled=True,
        ...     approval_required=["delete_user"],
        ...     notification_callback=notify_user,
        ...     prompt_message="Please review this action"
        ... )
    """
    enabled: bool = False
    
    # When to trigger HITL
    approval_required: List[str] = field(default_factory=list)  # Tool names requiring approval
    always_review: bool = False  # Review every agent response
    
    # HITL behavior
    timeout: Optional[int] = 300  # Timeout in seconds (5 min default)
    fallback: Literal["auto_approve", "auto_reject", "error"] = "error"
    
    # Custom HITL handler
    custom_handler: Optional[Callable[[Dict[str, Any]], Dict[str, Any]]] = None
    
    # UI/Notification
    notification_callback: Optional[Callable[[str], None]] = None
    prompt_message: Optional[str] = None
    
    # Advanced options
    require_reason: bool = False  # Require reason for approval/rejection
    allow_modification: bool = False  # Allow human to modify the action
    
    def __post_init__(self):
        """Validate HITL configuration"""
        if self.timeout is not None and self.timeout <= 0:
            raise ValidationError("HITL timeout must be positive")
        
        if self.fallback not in ["auto_approve", "auto_reject", "error"]:
            raise ValidationError(
                f"HITL fallback must be 'auto_approve', 'auto_reject', or 'error', got '{self.fallback}'"
            )
        
        if self.custom_handler and not callable(self.custom_handler):
            raise ValidationError("HITL custom_handler must be callable")
        
        if self.notification_callback and not callable(self.notification_callback):
            raise ValidationError("HITL notification_callback must be callable")
    
    def requires_approval(self, tool_name: str) -> bool:
        """
        Check if a tool requires human approval
        
        Args:
            tool_name: Name of the tool to check
            
        Returns:
            True if approval is required
        """
        if not self.enabled:
            return False
        
        if self.always_review:
            return True
        
        return tool_name in self.approval_required
    
    def notify(self, message: str):
        """
        Send notification if callback is configured
        
        Args:
            message: Notification message
        """
        if self.notification_callback:
            self.notification_callback(message)
    
    def __repr__(self) -> str:
        status = "enabled" if self.enabled else "disabled"
        tools_count = len(self.approval_required)
        return f"HITLConfig(status={status}, approval_required={tools_count} tools)"


@dataclass
class HITLRequest:
    """
    Represents a human-in-the-loop approval request
    
    This is created when an agent needs human approval to proceed.
    """
    request_id: str
    agent_name: str
    tool_name: Optional[str] = None
    action_description: str = ""
    state: Dict[str, Any] = field(default_factory=dict)
    
    # Response
    approved: Optional[bool] = None
    rejection_reason: Optional[str] = None
    modified_action: Optional[Dict[str, Any]] = None
    
    # Metadata
    timestamp: Optional[float] = None
    timeout_at: Optional[float] = None
    
    def approve(self, modified_action: Optional[Dict[str, Any]] = None):
        """Approve the request"""
        self.approved = True
        self.modified_action = modified_action
    
    def reject(self, reason: Optional[str] = None):
        """Reject the request"""
        self.approved = False
        self.rejection_reason = reason
    
    def is_pending(self) -> bool:
        """Check if request is still pending"""
        return self.approved is None
    
    def __repr__(self) -> str:
        status = "pending" if self.is_pending() else ("approved" if self.approved else "rejected")
        return f"HITLRequest(id={self.request_id}, agent={self.agent_name}, status={status})"
