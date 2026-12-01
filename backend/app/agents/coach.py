from app.agents.state import AgentState
from app.services.llm_provider import llm_client

def coach_agent_node(state: AgentState) -> AgentState:
    """
    Coach Agent: Creates personalized recommendations grounded in user data and RAG guidelines.
    """
    traces = state.get("agent_traces", [])
    traces.append({
        "agent": "Coach Agent",
        "action": "Synthesizing health metrics and formulating personalized lifestyle advice",
        "detail": f"Using {len(state.get('citations', []))} user citations and {len(state.get('guidelines', []))} clinical guidelines."
    })
    
    context = {
        "user_name": state.get("user_profile", {}).get("name", "User"),
        "health_score": state.get("health_score", {}),
        "citations": state.get("citations", []),
        "guidelines": state.get("guidelines", [])
    }
    
    system_prompt = (
        "You are the Coach Agent for VitalAgent. Ground all advice in the user's specific wearable data. "
        "Reference official guidelines (WHO, ICMR, NSF). Provide exactly 2-3 specific micro-actions. "
        "Keep advice empathetic, realistic, and non-prescriptive."
    )
    
    response = llm_client.generate(
        prompt=state.get("user_query", ""),
        system_prompt=system_prompt,
        context=context
    )
    
    state["raw_response"] = response
    state["agent_traces"] = traces
    return state
