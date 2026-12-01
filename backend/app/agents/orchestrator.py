from typing import Dict, Any
from app.agents.state import AgentState
from app.rag.vector_store import guideline_store

def orchestrator_node(state: AgentState) -> AgentState:
    """
    Orchestrator Agent: Understands intent, routes to specialist agent, retrieves RAG guidelines.
    """
    query = state.get("user_query", "").lower()
    traces = state.get("agent_traces", [])
    
    # Intent Classification
    if any(k in query for k in ["meal", "food", "calorie", "protein", "carbs", "diet", "nutrition", "eat", "lunch", "dinner", "breakfast"]):
        selected = "nutrition_agent"
    elif any(k in query for k in ["report", "weekly", "summary", "review", "progress this week"]):
        selected = "report_agent"
    elif any(k in query for k in ["remind", "nudge", "schedule", "alert", "water alarm", "bedtime reminder"]):
        selected = "reminder_agent"
    else:
        selected = "coach_agent"
        
    traces.append({
        "agent": "Orchestrator",
        "action": f"Classified intent and routed to {selected}",
        "detail": f"Query: '{state.get('user_query', '')[:60]}...'"
    })
    
    # Retrieve relevant RAG guidelines
    guidelines = guideline_store.search(query, top_k=2)
    if guidelines:
        traces.append({
            "agent": "Orchestrator",
            "action": "Retrieved clinical evidence from RAG",
            "detail": f"Sources: {', '.join(g['source'] for g in guidelines)}"
        })
        
    # Extract user data citations
    citations = []
    metrics = state.get("metrics_summary", {})
    if "steps" in metrics:
        citations.append(f"Steps: {int(metrics['steps']):,}")
    if "sleep_hours" in metrics:
        citations.append(f"Sleep: {metrics['sleep_hours']:.1f}h")
    if "resting_hr" in metrics:
        citations.append(f"Resting HR: {int(metrics['resting_hr'])} bpm")
        
    state["selected_agent"] = selected
    state["guidelines"] = guidelines
    state["citations"] = citations
    state["agent_traces"] = traces
    return state
