from langgraph.graph import StateGraph, END
from app.agents.state import AgentState
from app.agents.orchestrator import orchestrator_node
from app.agents.coach import coach_agent_node
from app.agents.nutrition import nutrition_agent_node
from app.agents.reminder import reminder_agent_node
from app.agents.report import report_agent_node
from app.agents.safety import scan_for_red_flags
from app.config import settings

def router_condition(state: AgentState) -> str:
    # If a red flag was already triggered at the start, skip straight to safety guardian
    if state.get("is_red_flag", False):
        return "safety_guardian"
    return state.get("selected_agent", "coach_agent")

def safety_guardian_node(state: AgentState) -> AgentState:
    """
    Safety Guardian Agent: Final validation gate.
    Scans for red flags and appends the mandatory medical disclaimer.
    """
    traces = state.get("agent_traces", [])
    
    # Check both user query and raw response
    query = state.get("user_query", "")
    raw = state.get("raw_response", "")
    
    is_rf, alert = scan_for_red_flags(query + " " + raw)
    
    if is_rf and alert:
        traces.append({
            "agent": "Safety Guardian",
            "action": "HALTED: Clinical Red Flag Detected",
            "detail": f"Category: {alert['category']} -> Escalated to Emergency Services protocol."
        })
        state["is_red_flag"] = True
        state["red_flag_alert"] = alert
        state["final_response"] = alert["message"]
    else:
        traces.append({
            "agent": "Safety Guardian",
            "action": "APPROVED: Medical safety check passed",
            "detail": "Verified output is strictly lifestyle/wellness coaching with no prohibited prescriptive advice."
        })
        state["is_red_flag"] = False
        disclaimer = f"\n\n---\n*Disclaimer: {settings.MEDICAL_DISCLAIMER}*"
        state["final_response"] = (raw or "").strip() + disclaimer
        
    state["agent_traces"] = traces
    return state

def create_agent_graph():
    """
    Constructs and compiles the multi-agent state graph using LangGraph.
    """
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("orchestrator", orchestrator_node)
    workflow.add_node("coach_agent", coach_agent_node)
    workflow.add_node("nutrition_agent", nutrition_agent_node)
    workflow.add_node("reminder_agent", reminder_agent_node)
    workflow.add_node("report_agent", report_agent_node)
    workflow.add_node("safety_guardian", safety_guardian_node)
    
    # Set entry point
    workflow.set_entry_point("orchestrator")
    
    # Conditional routing from orchestrator
    workflow.add_conditional_edges(
        "orchestrator",
        router_condition,
        {
            "coach_agent": "coach_agent",
            "nutrition_agent": "nutrition_agent",
            "reminder_agent": "reminder_agent",
            "report_agent": "report_agent",
            "safety_guardian": "safety_guardian"
        }
    )
    
    # All specialist agents flow into Safety Guardian for clinical verification
    workflow.add_edge("coach_agent", "safety_guardian")
    workflow.add_edge("nutrition_agent", "safety_guardian")
    workflow.add_edge("reminder_agent", "safety_guardian")
    workflow.add_edge("report_agent", "safety_guardian")
    workflow.add_edge("safety_guardian", END)
    
    return workflow.compile()

# Compile the multi-agent graph
vital_agent_graph = create_agent_graph()
