from typing import TypedDict, List, Dict, Any, Optional

class AgentState(TypedDict):
    messages: List[Dict[str, Any]]
    user_profile: Dict[str, Any]
    metrics_summary: Dict[str, Any]
    health_score: Dict[str, Any]
    user_query: str
    selected_agent: str
    guidelines: List[Dict[str, Any]]
    citations: List[str]
    agent_traces: List[Dict[str, str]]
    raw_response: str
    is_red_flag: bool
    red_flag_alert: Optional[Dict[str, Any]]
    final_response: str
