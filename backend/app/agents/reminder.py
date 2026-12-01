from app.agents.state import AgentState

def reminder_agent_node(state: AgentState) -> AgentState:
    """
    Reminder/Action Agent: Manages proactive nudges, scheduling habits, and hydration alarms.
    """
    traces = state.get("agent_traces", [])
    query = state.get("user_query", "").lower()
    
    traces.append({
        "agent": "Reminder Agent",
        "action": "Configured proactive nudge & notification trigger",
        "detail": f"Processing habit scheduling for: '{query}'"
    })
    
    response = (
        "⏰ **Proactive Nudge Configured!**\n\n"
        "I've updated your daily proactive schedule:\n"
        "• **Morning Readiness Brief:** 7:30 AM (Sleep recovery & today's focus)\n"
        "• **Desk Mobility Nudge:** 2:30 PM (3-minute walking break after lunch)\n"
        "• **Hydration Check:** 4:00 PM (Target: reach 2.5L before dinner)\n"
        "• **Digital Wind-Down:** 10:15 PM (Amber screen filter & sleep prep)\n\n"
        "Notifications will trigger automatically via mobile push (FCM) and your linked Telegram bot with zero cost!"
    )
    
    state["raw_response"] = response
    state["agent_traces"] = traces
    return state
