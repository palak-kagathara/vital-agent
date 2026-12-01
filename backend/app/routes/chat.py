import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, Conversation, Message, HealthScore, Metric
from app.schemas import ChatRequest, ChatResponse, AgentTraceStep
from app.agents.graph import vital_agent_graph
from app.config import settings

router = APIRouter(prefix="/chat", tags=["Agentic Health Chat"])

@router.post("", response_model=ChatResponse)
def chat_with_agent(payload: ChatRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == payload.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    # Get or create conversation
    conv = None
    if payload.conversation_id:
        conv = db.query(Conversation).filter(Conversation.id == payload.conversation_id).first()
    if not conv:
        conv = Conversation(user_id=user.id, title=f"Session: {payload.message[:30]}...")
        db.add(conv)
        db.commit()
        db.refresh(conv)
        
    # Save user message
    user_msg = Message(
        conversation_id=conv.id,
        role="user",
        content=payload.message
    )
    db.add(user_msg)
    db.commit()
    
    # Gather context
    latest_score = db.query(HealthScore).filter(HealthScore.user_id == user.id).order_by(HealthScore.date.desc()).first()
    recent_metrics = db.query(Metric).filter(Metric.user_id == user.id).order_by(Metric.timestamp.desc()).limit(10).all()
    metrics_summary = {m.metric_type: m.value for m in recent_metrics}
    
    # Sub-scores structure
    subscores = []
    if latest_score:
        subscores = [
            {"name": "Activity", "score": latest_score.activity_subscore, "key_metric": f"{int(metrics_summary.get('steps', 8000)):,} steps"},
            {"name": "Sleep", "score": latest_score.sleep_subscore, "key_metric": f"{metrics_summary.get('sleep_hours', 7.2):.1f} hrs"},
            {"name": "Nutrition", "score": latest_score.nutrition_subscore, "key_metric": "Daily macros"},
            {"name": "Heart & Vitals", "score": latest_score.heart_subscore, "key_metric": f"{int(metrics_summary.get('resting_hr', 64))} bpm RHR"},
            {"name": "Body Composition", "score": latest_score.body_subscore, "key_metric": f"{user.weight_kg} kg"},
            {"name": "Mental Wellbeing", "score": latest_score.mental_subscore, "key_metric": "Stress 4/10"}
        ]
        
    # Invoke LangGraph Multi-Agent Flow
    graph_input = {
        "messages": [],
        "user_profile": {
            "name": user.name,
            "age": user.age,
            "goal": user.primary_goal,
            "conditions": user.known_conditions,
            "weight_kg": user.weight_kg,
            "height_cm": user.height_cm
        },
        "metrics_summary": metrics_summary,
        "health_score": {
            "overall_score": latest_score.overall_score if latest_score else 75.0,
            "status": "Good" if (latest_score and latest_score.overall_score >= 72) else "Fair",
            "subscores": subscores
        },
        "user_query": payload.message,
        "agent_traces": []
    }
    
    graph_output = vital_agent_graph.invoke(graph_input)
    
    # Persist assistant response
    traces_list = graph_output.get("agent_traces", [])
    agents_invoked = list(set([t["agent"] for t in traces_list]))
    citations = graph_output.get("citations", [])
    is_red_flag = graph_output.get("is_red_flag", False)
    final_text = graph_output.get("final_response", "")
    
    assist_msg = Message(
        conversation_id=conv.id,
        role="assistant",
        content=final_text,
        tool_calls=json.dumps(graph_output.get("tool_calls", [])),
        agents_invoked=json.dumps(agents_invoked),
        citations=json.dumps(citations),
        is_red_flag=is_red_flag
    )
    db.add(assist_msg)
    db.commit()
    
    return ChatResponse(
        conversation_id=conv.id,
        response=final_text,
        agents_invoked=agents_invoked,
        tool_calls=[],
        data_citations=citations,
        is_red_flag=is_red_flag,
        agent_traces=[AgentTraceStep(agent=t["agent"], action=t["action"], detail=t["detail"]) for t in traces_list],
        disclaimer=settings.MEDICAL_DISCLAIMER
    )

@router.get("/history")
def get_chat_history(conversation_id: int = None, user_id: int = 1, db: Session = Depends(get_db)):
    if not conversation_id:
        conv = db.query(Conversation).filter(Conversation.user_id == user_id).order_by(Conversation.created_at.desc()).first()
        if not conv:
            return {"conversation_id": None, "messages": []}
        conversation_id = conv.id
        
    messages = db.query(Message).filter(Message.conversation_id == conversation_id).order_by(Message.created_at.asc()).all()
    return {
        "conversation_id": conversation_id,
        "messages": [
            {
                "id": m.id,
                "role": m.role,
                "content": m.content,
                "is_red_flag": m.is_red_flag,
                "created_at": str(m.created_at),
                "agents_invoked": json.loads(m.agents_invoked) if m.agents_invoked else []
            }
            for m in messages
        ]
    }
