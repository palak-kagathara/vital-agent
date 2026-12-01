from app.agents.state import AgentState
from app.services.food_service import search_food
from app.services.llm_provider import llm_client

def nutrition_agent_node(state: AgentState) -> AgentState:
    """
    Nutrition Agent: Food query analysis, calorie/macro breakdowns, diet optimization.
    """
    traces = state.get("agent_traces", [])
    query = state.get("user_query", "")
    
    # Try searching foods if query mentions specific foods
    food_results = search_food(query)
    food_context_str = ""
    if food_results:
        top = food_results[0]
        food_context_str = f"Food matched: {top['name']} ({top.get('portion', '100g')}) -> {top['calories']} kcal, {top['protein_g']}g protein, {top['carbs_g']}g carbs, {top['fat_g']}g fat."
        
    traces.append({
        "agent": "Nutrition Agent",
        "action": "Queried Open Food Facts / ICMR Food Database",
        "detail": food_context_str or "Analyzing daily macro balance"
    })
    
    context = {
        "user_name": state.get("user_profile", {}).get("name", "User"),
        "health_score": state.get("health_score", {}),
        "citations": state.get("citations", []),
        "guidelines": state.get("guidelines", []),
        "food_lookup": food_results
    }
    
    system_prompt = (
        "You are the Nutrition Agent for VitalAgent. Analyze the user's meal query. "
        "Provide calorie and macro estimates (protein, carbs, fat, fiber). "
        "Reference ICMR-NIN nutritional standards and suggest a practical meal improvement."
    )
    
    response = llm_client.generate(
        prompt=query,
        system_prompt=system_prompt,
        context=context
    )
    
    state["raw_response"] = response
    state["agent_traces"] = traces
    return state
