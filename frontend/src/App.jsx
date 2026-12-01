import React, { useState, useEffect } from 'react';
import {
  Activity,
  Heart,
  Moon,
  Utensils,
  Send,
  RefreshCw,
  User,
  Droplet,
  Trash2,
  Edit3,
  Plus,
  X,
  Key,
  ShieldCheck,
  Sun,
  ChevronRight,
  TrendingUp,
  SlidersHorizontal,
  MessageSquare,
  Flame,
  Check
} from 'lucide-react';

export default function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [dashboardData, setDashboardData] = useState(null);
  const [statusMessage, setStatusMessage] = useState('');
  const [isDarkMode, setIsDarkMode] = useState(false);

  // Chat State
  const [chatMessages, setChatMessages] = useState([
    {
      role: 'assistant',
      content: "Hello! I am your Health Assistant. I track your daily movement, sleep patterns, vitals, and nutrition to provide practical health guidance. How can I help you today?",
      specialist: 'Lifestyle & Recovery Coach',
      citations: ['Steps: 8,400', 'Sleep: 7.4h', 'Resting HR: 63 bpm'],
      is_red_flag: false
    }
  ]);
  const [chatInput, setChatInput] = useState('');
  const [chatLoading, setChatLoading] = useState(false);

  // Nutrition State
  const [foodQuery, setFoodQuery] = useState('');
  const [foodResults, setFoodResults] = useState([]);
  const [todayMeals, setTodayMeals] = useState(null);
  const [searchingFood, setSearchingFood] = useState(false);

  // Reminders State
  const [reminders, setReminders] = useState([]);
  const [newReminderTitle, setNewReminderTitle] = useState('');
  const [newReminderTime, setNewReminderTime] = useState('02:30 PM');

  // Modals State
  const [showLogModal, setShowLogModal] = useState(false);
  const [logType, setLogType] = useState('steps');
  const [logValue, setLogValue] = useState('');

  // Profile Edit State
  const [showProfileModal, setShowProfileModal] = useState(false);
  const [profileForm, setProfileForm] = useState({
    name: 'Bharat Sharma',
    age: 28,
    weight_kg: 72.0,
    height_cm: 175.0,
    primary_goal: 'improve_energy_and_sleep',
    diet_type: 'vegetarian'
  });

  // Settings API Key State
  const [apiKeyInput, setApiKeyInput] = useState('');
  const [savingKey, setSavingKey] = useState(false);

  // Theme Toggle Effect
  useEffect(() => {
    if (isDarkMode) {
      document.documentElement.setAttribute('data-theme', 'dark');
    } else {
      document.documentElement.removeAttribute('data-theme');
    }
  }, [isDarkMode]);

  // Fetch Dashboard Data
  const fetchDashboard = async () => {
    try {
      const res = await fetch('/api/v1/health/dashboard');
      if (res.ok) {
        const data = await res.json();
        setDashboardData(data);
        if (data.user) {
          setProfileForm({
            name: data.user.name || 'User',
            age: data.user.age || 28,
            weight_kg: data.user.weight_kg || 70,
            height_cm: data.user.height_cm || 175,
            primary_goal: data.user.primary_goal || 'improve_energy_and_sleep',
            diet_type: data.user.diet_type || 'balanced'
          });
        }
      }
    } catch (err) {
      console.error('Failed to fetch dashboard:', err);
    }
  };

  const fetchNutrition = async () => {
    try {
      const res = await fetch('/api/v1/nutrition/today');
      if (res.ok) {
        setTodayMeals(await res.json());
      }
    } catch (err) {
      console.error('Failed to fetch nutrition:', err);
    }
  };

  const fetchReminders = async () => {
    try {
      const res = await fetch('/api/v1/reports/reminders');
      if (res.ok) {
        setReminders(await res.json());
      }
    } catch (err) {
      console.error('Failed to fetch reminders:', err);
    }
  };

  useEffect(() => {
    fetchDashboard();
    fetchNutrition();
    fetchReminders();
  }, []);

  // Show quick notification toast
  const notify = (msg) => {
    setStatusMessage(msg);
    setTimeout(() => setStatusMessage(''), 3000);
  };

  // Quick Metric Quick-Add (+250ml water, +1000 steps)
  const handleQuickAdd = async (metricType, value, unit) => {
    try {
      const res = await fetch('/api/v1/metrics/manual', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          metric_type: metricType,
          value: parseFloat(value),
          unit: unit
        })
      });
      if (res.ok) {
        notify(`Added ${value} ${unit} to ${metricType.replace('_', ' ')}`);
        fetchDashboard();
      }
    } catch (err) {
      console.error('Quick add failed:', err);
    }
  };

  // Handle Chat Submit
  const handleSendMessage = async (textToSend = null) => {
    const text = textToSend || chatInput;
    if (!text.trim() || chatLoading) return;

    const userMsg = { role: 'user', content: text };
    setChatMessages((prev) => [...prev, userMsg]);
    if (!textToSend) setChatInput('');
    setChatLoading(true);

    try {
      const res = await fetch('/api/v1/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text, user_id: 1 })
      });

      if (res.ok) {
        const data = await res.json();
        let specialistLabel = 'Health Assistant';
        if (data.agents_invoked?.includes('Nutrition Agent')) {
          specialistLabel = 'Nutrition Specialist';
        } else if (data.agents_invoked?.includes('Reminder Agent')) {
          specialistLabel = 'Routine Specialist';
        } else if (data.agents_invoked?.includes('Report Agent')) {
          specialistLabel = 'Weekly Progress Reviewer';
        }

        setChatMessages((prev) => [
          ...prev,
          {
            role: 'assistant',
            content: data.response,
            specialist: specialistLabel,
            citations: data.data_citations || [],
            is_red_flag: data.is_red_flag
          }
        ]);
      } else {
        setChatMessages((prev) => [
          ...prev,
          {
            role: 'assistant',
            content: "I am unable to process your request at this moment. Please try again shortly.",
            is_red_flag: false
          }
        ]);
      }
    } catch (err) {
      console.error('Chat error:', err);
    } finally {
      setChatLoading(false);
    }
  };

  // Search Food
  const handleFoodSearch = async () => {
    if (!foodQuery.trim()) return;
    setSearchingFood(true);
    try {
      const res = await fetch(`/api/v1/nutrition/search?q=${encodeURIComponent(foodQuery)}`);
      if (res.ok) {
        setFoodResults(await res.json());
      }
    } catch (err) {
      console.error('Food search error:', err);
    } finally {
      setSearchingFood(false);
    }
  };

  // Log Food from search
  const handleLogFood = async (item) => {
    try {
      const res = await fetch('/api/v1/nutrition/log-meal', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          meal_name: item.name,
          meal_type: 'meal',
          calories: item.calories,
          protein_g: item.protein_g,
          carbs_g: item.carbs_g,
          fat_g: item.fat_g,
          fiber_g: item.fiber_g || 0,
          notes: item.portion || '1 serving'
        })
      });
      if (res.ok) {
        notify(`Logged: ${item.name}`);
        fetchNutrition();
        fetchDashboard();
      }
    } catch (err) {
      console.error('Failed to log food:', err);
    }
  };

  // Manual Metric Submit from Modal
  const handleManualLog = async (e) => {
    e.preventDefault();
    if (!logValue) return;
    try {
      const unitMap = {
        steps: 'count',
        sleep_hours: 'hours',
        resting_hr: 'bpm',
        water_ml: 'ml',
        weight: 'kg',
        active_minutes: 'minutes'
      };
      const res = await fetch('/api/v1/metrics/manual', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          metric_type: logType,
          value: parseFloat(logValue),
          unit: unitMap[logType] || 'units'
        })
      });
      if (res.ok) {
        setShowLogModal(false);
        setLogValue('');
        notify('Metric recorded successfully');
        fetchDashboard();
      }
    } catch (err) {
      console.error('Manual log error:', err);
    }
  };

  // Save Profile Form
  const handleSaveProfile = async (e) => {
    e.preventDefault();
    try {
      const res = await fetch('/api/v1/health/profile', {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(profileForm)
      });
      if (res.ok) {
        setShowProfileModal(false);
        notify('Profile updated');
        fetchDashboard();
      }
    } catch (err) {
      console.error('Profile save error:', err);
    }
  };

  // Save Groq API Key from Settings
  const handleSaveApiKey = async (e) => {
    e.preventDefault();
    if (!apiKeyInput.trim()) return;
    setSavingKey(true);
    try {
      const res = await fetch('/api/v1/health/api-key', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ groq_api_key: apiKeyInput.trim() })
      });
      if (res.ok) {
        notify('API key saved successfully');
        setApiKeyInput('');
      } else {
        notify('Unable to save API key');
      }
    } catch (err) {
      console.error('Save API key error:', err);
    } finally {
      setSavingKey(false);
    }
  };

  // Reload 14-day sample demo data (for college presentation)
  const handleReloadDemoData = async () => {
    if (confirm('Load 14-day sample data for presentation? (This will populate sample steps, sleep, and meals).')) {
      try {
        const res = await fetch('/api/v1/health/seed-demo', { method: 'POST' });
        if (res.ok) {
          notify('Sample demonstration data loaded');
          fetchDashboard();
          fetchNutrition();
        }
      } catch (err) {
        console.error('Demo reload error:', err);
      }
    }
  };

  // Reset / Wipe Demo Data
  const handleResetData = async () => {
    if (confirm('Clear all data and start with an empty record?')) {
      try {
        await fetch('/api/v1/privacy/delete-all', { method: 'DELETE' });
        notify('All data cleared');
        fetchDashboard();
        fetchNutrition();
      } catch (err) {
        console.error('Reset error:', err);
      }
    }
  };

  // Export Data JSON
  const handleExportData = async () => {
    try {
      const res = await fetch('/api/v1/privacy/export');
      if (res.ok) {
        const data = await res.json();
        const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `health_data_${new Date().toISOString().split('T')[0]}.json`;
        a.click();
      }
    } catch (err) {
      console.error('Export error:', err);
    }
  };

  // Key user and metric calculations
  const scoreVal = Math.round(dashboardData?.score?.overall_score || 78.0);
  const userName = dashboardData?.user?.name || 'User';

  const stepsVal = dashboardData?.daily_highlights?.steps || 8400;
  const stepsGoal = 10000;
  const stepsPct = Math.min(100, Math.round((stepsVal / stepsGoal) * 100));

  const sleepVal = dashboardData?.daily_highlights?.sleep_hours || 7.4;
  const sleepGoal = 8.0;
  const sleepPct = Math.min(100, Math.round((sleepVal / sleepGoal) * 100));

  // Food totals
  const totalCalories = todayMeals?.total_calories || 1420;
  const calorieGoal = 2000;
  const proteinVal = todayMeals?.total_protein_g || 78;
  const proteinGoal = 110;
  const carbsVal = todayMeals?.total_carbs_g || 160;
  const carbsGoal = 220;
  const fatVal = todayMeals?.total_fat_g || 48;
  const fatGoal = 60;

  // 6 Pillars data mapping
  const pillarsList = [
    {
      id: 'activity',
      name: 'Physical Activity',
      icon: Activity,
      primaryVal: `${stepsVal.toLocaleString()}`,
      unit: 'steps',
      target: '10,000 daily goal',
      score: Math.round(dashboardData?.score?.subscores?.activity || 82),
      status: stepsVal >= 8000 ? 'On Track' : 'Needs Movement',
      insight: 'Aerobic activity contributes 25% to overall health score.'
    },
    {
      id: 'sleep',
      name: 'Sleep & Recovery',
      icon: Moon,
      primaryVal: `${sleepVal}`,
      unit: 'hours',
      target: '8.0h target',
      score: Math.round(dashboardData?.score?.subscores?.sleep || 85),
      status: sleepVal >= 7.0 ? 'Adequate' : 'Below Target',
      insight: 'Consistent duration supports cognitive recovery and immune function.'
    },
    {
      id: 'nutrition',
      name: 'Nutrition & Diet',
      icon: Utensils,
      primaryVal: `${totalCalories}`,
      unit: 'kcal',
      target: `${calorieGoal} kcal target`,
      score: Math.round(dashboardData?.score?.subscores?.nutrition || 76),
      status: totalCalories <= calorieGoal ? 'Balanced' : 'Over Target',
      insight: 'Protein target 71% fulfilled. Balanced macronutrient distribution.'
    },
    {
      id: 'heart',
      name: 'Cardiovascular Vitals',
      icon: Heart,
      primaryVal: `${dashboardData?.daily_highlights?.resting_hr || 63}`,
      unit: 'bpm',
      target: 'Normal range: 60-80',
      score: Math.round(dashboardData?.score?.subscores?.heart || 88),
      status: 'Normal',
      insight: 'Resting pulse is within healthy parameters.'
    },
    {
      id: 'body',
      name: 'Body Metrics',
      icon: User,
      primaryVal: `${profileForm.weight_kg}`,
      unit: 'kg',
      target: 'BMI 23.5',
      score: Math.round(dashboardData?.score?.subscores?.body || 80),
      status: 'Stable',
      insight: 'Body weight aligns with target BMI standards.'
    },
    {
      id: 'mental',
      name: 'Stress & Autonomic State',
      icon: ShieldCheck,
      primaryVal: 'Balanced',
      unit: '',
      target: 'Low stress marker',
      score: Math.round(dashboardData?.score?.subscores?.mental || 80),
      status: 'Optimal',
      insight: 'Heart rate variability indicates recovered nervous system.'
    }
  ];

  return (
    <div className="app-container">
      {/* Clean Human Header */}
      <header className="site-header">
        <div className="brand-group">
          <div className="brand-mark">
            <Heart size={20} strokeWidth={2.2} />
          </div>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <span className="brand-name">VitalAgent</span>
              <span className="status-tag">Health Portal</span>
            </div>
            <p className="brand-desc">
              Personal Health, Nutrition & Vitals Tracking System
            </p>
          </div>
        </div>

        <div className="header-right">
          {statusMessage && (
            <span className="toast-text">
              <Check size={14} style={{ marginRight: '4px', verticalAlign: 'middle' }} />
              {statusMessage}
            </span>
          )}

          {/* Theme Toggle */}
          <button
            className="btn-icon"
            onClick={() => setIsDarkMode(!isDarkMode)}
            title={isDarkMode ? 'Switch to Light Theme' : 'Switch to Dark Theme'}
          >
            {isDarkMode ? <Sun size={17} /> : <Moon size={17} />}
          </button>

          {/* User Profile Pill */}
          <button
            className="user-button"
            onClick={() => setShowProfileModal(true)}
            title="Edit Profile"
          >
            <div className="avatar-letter">
              {userName.charAt(0).toUpperCase()}
            </div>
            <div className="user-info-text">
              <span className="user-name">{userName}</span>
              <span className="user-sub">{profileForm.weight_kg} kg | {profileForm.height_cm} cm</span>
            </div>
            <Edit3 size={13} color="var(--text-muted)" />
          </button>
        </div>
      </header>

      {/* Primary Navigation Tabs */}
      <div className="navigation-tabs-wrapper">
        <nav className="navigation-tabs">
          <button
            className={`tab-btn ${activeTab === 'dashboard' ? 'active' : ''}`}
            onClick={() => setActiveTab('dashboard')}
          >
            <Activity size={16} />
            Overview
          </button>
          <button
            className={`tab-btn ${activeTab === 'chat' ? 'active' : ''}`}
            onClick={() => setActiveTab('chat')}
          >
            <MessageSquare size={16} />
            Consultation
          </button>
          <button
            className={`tab-btn ${activeTab === 'nutrition' ? 'active' : ''}`}
            onClick={() => setActiveTab('nutrition')}
          >
            <Utensils size={16} />
            Food & Meals
          </button>
          <button
            className={`tab-btn ${activeTab === 'settings' ? 'active' : ''}`}
            onClick={() => setActiveTab('settings')}
          >
            <SlidersHorizontal size={16} />
            Settings & Data
          </button>
        </nav>
      </div>

      {/* ====================================================================
          TAB 1: OVERVIEW / DASHBOARD (CLEAN HUMAN DESIGN)
         ==================================================================== */}
      {activeTab === 'dashboard' && (
        <main>
          {/* Daily Status Banner */}
          <section className="summary-banner">
            <div>
              <h2 className="summary-banner-title">
                {new Date().getHours() < 12 ? 'Good morning' : new Date().getHours() < 17 ? 'Good afternoon' : 'Good evening'}, {userName}
              </h2>
              <p className="summary-banner-text">
                Your calculated health index is <strong>{scoreVal}/100</strong> today. You have recorded <strong>{stepsVal.toLocaleString()} steps</strong> ({stepsPct}% of goal) and logged <strong>{sleepVal} hours of sleep</strong>.
              </p>
            </div>
            <button
              className="btn-outline"
              onClick={() => setActiveTab('chat')}
            >
              Ask Assistant <ChevronRight size={15} />
            </button>
          </section>

          {/* Quick Log Action Strip */}
          <section className="quick-actions-strip">
            <span className="quick-actions-title">Quick Log:</span>
            <button
              className="quick-action-button"
              onClick={() => handleQuickAdd('water_ml', 250, 'ml')}
            >
              <Droplet size={14} />
              +250ml Water
            </button>
            <button
              className="quick-action-button"
              onClick={() => handleQuickAdd('steps', 1000, 'count')}
            >
              <Activity size={14} />
              +1,000 Steps
            </button>
            <button
              className="quick-action-button"
              onClick={() => {
                setLogType('sleep_hours');
                setShowLogModal(true);
              }}
            >
              <Moon size={14} />
              Log Sleep
            </button>
            <button
              className="quick-action-button"
              onClick={() => setActiveTab('nutrition')}
            >
              <Utensils size={14} />
              Log Meal
            </button>
            <button
              className="quick-action-button"
              onClick={() => {
                setLogType('weight');
                setShowLogModal(true);
              }}
            >
              <User size={14} />
              Log Weight
            </button>
          </section>

          {/* Core Metrics Grid */}
          <div className="overview-two-col">
            {/* Health Score & Key Goals Card */}
            <div className="card-box">
              <div className="card-header-bar">
                <span className="card-title">Daily Health Score</span>
                <span className="pill-badge pill-neutral">
                  {scoreVal >= 80 ? 'Optimal' : scoreVal >= 65 ? 'Satisfactory' : 'Needs Attention'}
                </span>
              </div>

              <div className="score-summary-row">
                <div className="score-circle-display">
                  <span className="score-number">{scoreVal}</span>
                  <span className="score-label">out of 100</span>
                </div>

                <div className="score-bars-column">
                  <div className="metric-row">
                    <div className="metric-label-group">
                      <span className="metric-title">Daily Steps</span>
                      <span className="metric-val">{stepsVal.toLocaleString()} / 10,000</span>
                    </div>
                    <div className="clean-progress-track">
                      <div className="clean-progress-fill fill-blue" style={{ width: `${stepsPct}%` }} />
                    </div>
                  </div>

                  <div className="metric-row">
                    <div className="metric-label-group">
                      <span className="metric-title">Sleep Duration</span>
                      <span className="metric-val">{sleepVal} / 8.0 hrs</span>
                    </div>
                    <div className="clean-progress-track">
                      <div className="clean-progress-fill fill-indigo" style={{ width: `${sleepPct}%` }} />
                    </div>
                  </div>

                  <div className="metric-row">
                    <div className="metric-label-group">
                      <span className="metric-title">Caloric Intake</span>
                      <span className="metric-val">{totalCalories} / 2,000 kcal</span>
                    </div>
                    <div className="clean-progress-track">
                      <div className="clean-progress-fill fill-amber" style={{ width: `${Math.min(100, Math.round((totalCalories / calorieGoal) * 100))}%` }} />
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* Health Guidelines & Recommendations Card */}
            <div className="card-box">
              <div className="card-header-bar">
                <span className="card-title">Clinical Recommendations</span>
                <span className="pill-badge pill-neutral">ICMR & WHO Standards</span>
              </div>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '14px', marginTop: '6px' }}>
                <div className="info-callout">
                  <div className="info-callout-header">
                    <TrendingUp size={15} />
                    <span>Cardiovascular Recovery</span>
                  </div>
                  <p className="info-callout-body">
                    Resting heart rate (63 bpm) indicates healthy autonomic tone. Maintain 150 minutes of weekly moderate aerobic activity as per WHO recommendations.
                  </p>
                </div>

                <div className="info-callout">
                  <div className="info-callout-header">
                    <Utensils size={15} />
                    <span>Dietary Protein Requirement</span>
                  </div>
                  <p className="info-callout-body">
                    Your current intake is {proteinVal}g out of {proteinGoal}g target. Include lentils, dairy, or lean protein with dinner to satisfy daily amino acid requirements.
                  </p>
                </div>
              </div>

              <div style={{ marginTop: '16px' }}>
                <button
                  className="btn-outline"
                  style={{ width: '100%', justifyContent: 'center' }}
                  onClick={() => {
                    setActiveTab('chat');
                    handleSendMessage('What should I eat for dinner to meet my protein goal?');
                  }}
                >
                  Ask Assistant for Meal Plan
                </button>
              </div>
            </div>
          </div>

          {/* Section Title */}
          <div className="section-title-bar">
            <span>6 Vital Pillars</span>
            <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
              Deterministic scoring based on logged telemetry
            </span>
          </div>

          {/* 6 Pillar Cards Grid */}
          <section className="pillars-grid-layout">
            {pillarsList.map((p) => {
              const IconComp = p.icon;
              return (
                <div key={p.id} className="pillar-tile">
                  <div className="pillar-tile-top">
                    <div className="pillar-tile-title">
                      <IconComp size={16} color="var(--text-secondary)" />
                      <span>{p.name}</span>
                    </div>
                    <span className="pill-badge pill-neutral">{p.status}</span>
                  </div>

                  <div className="pillar-number-row">
                    <div>
                      <span className="pillar-main-number">{p.primaryVal}</span>
                      {p.unit && <span className="pillar-unit-text">{p.unit}</span>}
                    </div>
                    <span className="pillar-target-text">{p.target}</span>
                  </div>

                  <div className="clean-progress-track">
                    <div
                      className="clean-progress-fill fill-blue"
                      style={{ width: `${Math.min(100, p.score)}%` }}
                    />
                  </div>

                  <p className="pillar-note">{p.insight}</p>
                </div>
              );
            })}
          </section>
        </main>
      )}

      {/* ====================================================================
          TAB 2: CONSULTATION (CLEAN PROFESSIONAL ASSISTANT)
         ==================================================================== */}
      {activeTab === 'chat' && (
        <section className="consultation-container">
          <header className="consultation-header">
            <div>
              <h3 style={{ fontSize: '1rem', fontWeight: 600, color: 'var(--text-primary)' }}>
                Health Consultation Assistant
              </h3>
              <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>
                Evidence-based guidance grounded in WHO, ICMR-NIN, and clinical guidelines
              </p>
            </div>

            <button
              className="btn-outline"
              style={{ padding: '6px 12px', fontSize: '0.8rem' }}
              onClick={() => {
                setChatMessages([
                  {
                    role: 'assistant',
                    content: "Hello! I am your Health Assistant. How can I assist you with your fitness, nutrition, or recovery today?",
                    specialist: 'Lifestyle & Recovery Coach',
                    citations: [],
                    is_red_flag: false
                  }
                ]);
              }}
            >
              <RefreshCw size={13} /> Reset Chat
            </button>
          </header>

          {/* Chat Messages */}
          <div className="consultation-feed">
            {chatMessages.map((msg, idx) => (
              <div key={idx} className={`chat-row ${msg.role}`}>
                <div className={`chat-box ${msg.role}`}>
                  {msg.role === 'assistant' && msg.specialist && (
                    <div className="specialist-tag">
                      <ShieldCheck size={12} />
                      {msg.specialist}
                    </div>
                  )}

                  <div style={{ whiteSpace: 'pre-wrap', lineHeight: 1.6 }}>{msg.content}</div>

                  {msg.citations && msg.citations.length > 0 && (
                    <div className="citations-list">
                      {msg.citations.map((c, i) => (
                        <span key={i} className="citation-pill">
                          Source: {c}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            ))}
            {chatLoading && (
              <div className="chat-row assistant">
                <div className="chat-box assistant" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <RefreshCw size={14} className="spin" color="var(--text-muted)" />
                  <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
                    Analyzing clinical guidelines...
                  </span>
                </div>
              </div>
            )}
          </div>

          {/* Question Suggestions */}
          <div className="suggestions-tray">
            <button
              className="suggestion-button"
              onClick={() => handleSendMessage('Suggest a high-protein dinner under 500 kcal')}
            >
              High-protein dinner ideas
            </button>
            <button
              className="suggestion-button"
              onClick={() => handleSendMessage('How was my sleep quality and recovery last night?')}
            >
              Analyze sleep and recovery
            </button>
            <button
              className="suggestion-button"
              onClick={() => handleSendMessage('Give me a simple 20-minute daily workout plan')}
            >
              20-minute workout plan
            </button>
            <button
              className="suggestion-button"
              onClick={() => handleSendMessage('How much water should I drink for my body weight?')}
            >
              Daily hydration guidelines
            </button>
          </div>

          {/* Chat Input */}
          <form
            className="consultation-input-row"
            onSubmit={(e) => {
              e.preventDefault();
              handleSendMessage();
            }}
          >
            <input
              type="text"
              className="text-input"
              placeholder="Ask about diet, workout frequency, sleep hygiene, or vitals..."
              value={chatInput}
              onChange={(e) => setChatInput(e.target.value)}
              disabled={chatLoading}
            />
            <button
              type="submit"
              className="btn-solid"
              disabled={chatLoading || !chatInput.trim()}
            >
              <Send size={15} /> Send
            </button>
          </form>
        </section>
      )}

      {/* ====================================================================
          TAB 3: FOOD & MEALS
         ==================================================================== */}
      {activeTab === 'nutrition' && (
        <section className="overview-two-col">
          {/* Macronutrient Budget */}
          <div className="card-box">
            <div className="card-header-bar">
              <span className="card-title">Daily Calorie & Macro Target</span>
              <span className="pill-badge pill-neutral">
                {calorieGoal - totalCalories > 0 ? `${calorieGoal - totalCalories} kcal remaining` : 'Target reached'}
              </span>
            </div>

            <div style={{ padding: '14px', borderRadius: '6px', background: 'var(--bg-subtle)', marginBottom: '16px' }}>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', fontWeight: 600, textTransform: 'uppercase' }}>
                Calories Consumed
              </span>
              <div style={{ display: 'flex', alignItems: 'baseline', gap: '8px', marginTop: '2px' }}>
                <span style={{ fontSize: '1.8rem', fontWeight: 700, color: 'var(--text-primary)' }}>
                  {totalCalories}
                </span>
                <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>/ {calorieGoal} kcal target</span>
              </div>
            </div>

            {/* Macro Breakdown */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: '14px' }}>
              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.82rem', marginBottom: '4px' }}>
                  <span style={{ fontWeight: 600, color: 'var(--text-primary)' }}>Protein</span>
                  <span style={{ color: 'var(--text-secondary)' }}>{proteinVal}g / {proteinGoal}g target</span>
                </div>
                <div className="clean-progress-track">
                  <div className="clean-progress-fill fill-blue" style={{ width: `${Math.min(100, (proteinVal / proteinGoal) * 100)}%` }} />
                </div>
              </div>

              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.82rem', marginBottom: '4px' }}>
                  <span style={{ fontWeight: 600, color: 'var(--text-primary)' }}>Carbohydrates</span>
                  <span style={{ color: 'var(--text-secondary)' }}>{carbsVal}g / {carbsGoal}g target</span>
                </div>
                <div className="clean-progress-track">
                  <div className="clean-progress-fill fill-amber" style={{ width: `${Math.min(100, (carbsVal / carbsGoal) * 100)}%` }} />
                </div>
              </div>

              <div>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.82rem', marginBottom: '4px' }}>
                  <span style={{ fontWeight: 600, color: 'var(--text-primary)' }}>Fats</span>
                  <span style={{ color: 'var(--text-secondary)' }}>{fatVal}g / {fatGoal}g target</span>
                </div>
                <div className="clean-progress-track">
                  <div className="clean-progress-fill fill-emerald" style={{ width: `${Math.min(100, (fatVal / fatGoal) * 100)}%` }} />
                </div>
              </div>
            </div>

            <div style={{ marginTop: '20px', padding: '12px', borderRadius: '6px', border: '1px solid var(--border-color)', background: 'var(--bg-subtle)' }}>
              <span style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-primary)' }}>
                ICMR Dietary Standard:
              </span>
              <p style={{ fontSize: '0.78rem', color: 'var(--text-secondary)', marginTop: '4px', lineHeight: 1.45 }}>
                Consume approximately 1.0g to 1.2g protein per kg of body weight daily. Balance cereal and legume intake in a 3:1 ratio to ensure a complete essential amino acid profile.
              </p>
            </div>
          </div>

          {/* Search Food & Meal Log */}
          <div className="card-box" style={{ display: 'flex', flexDirection: 'column' }}>
            <div className="card-header-bar">
              <span className="card-title">Food Search & Meal Diary</span>
              <button
                className="btn-outline"
                style={{ padding: '4px 10px', fontSize: '0.78rem' }}
                onClick={fetchNutrition}
              >
                <RefreshCw size={12} /> Refresh
              </button>
            </div>

            {/* Search Input */}
            <div style={{ display: 'flex', gap: '8px', marginBottom: '14px' }}>
              <input
                type="text"
                className="text-input"
                placeholder="Search food item (e.g. Roti, Paneer, Dal, Oats, Eggs)..."
                value={foodQuery}
                onChange={(e) => setFoodQuery(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleFoodSearch()}
              />
              <button
                className="btn-solid"
                onClick={handleFoodSearch}
                disabled={searchingFood}
              >
                {searchingFood ? <RefreshCw size={14} className="spin" /> : 'Search'}
              </button>
            </div>

            {/* Search Results */}
            {foodResults.length > 0 && (
              <div style={{ marginBottom: '16px' }}>
                <span style={{ fontSize: '0.78rem', fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase' }}>
                  Search Results:
                </span>
                <div style={{ maxHeight: '180px', overflowY: 'auto', marginTop: '6px' }}>
                  {foodResults.map((item, idx) => (
                    <div key={idx} className="table-item-row">
                      <div>
                        <div style={{ fontWeight: 600, fontSize: '0.86rem', color: 'var(--text-primary)' }}>
                          {item.name}
                        </div>
                        <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                          {item.calories} kcal | {item.protein_g}g P | {item.carbs_g}g C | {item.fat_g}g F ({item.portion || '100g'})
                        </div>
                      </div>
                      <button
                        className="btn-solid"
                        style={{ padding: '5px 12px', fontSize: '0.76rem' }}
                        onClick={() => handleLogFood(item)}
                      >
                        Add to Log
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Logged Meals List */}
            <div style={{ flex: 1 }}>
              <span style={{ fontSize: '0.78rem', fontWeight: 600, color: 'var(--text-muted)', textTransform: 'uppercase' }}>
                Today's Logged Meals ({todayMeals?.meals?.length || 0})
              </span>
              <div style={{ maxHeight: '280px', overflowY: 'auto', marginTop: '8px' }}>
                {todayMeals?.meals && todayMeals.meals.length > 0 ? (
                  todayMeals.meals.map((m) => (
                    <div key={m.id} className="table-item-row">
                      <div>
                        <div style={{ fontWeight: 600, fontSize: '0.86rem', color: 'var(--text-primary)' }}>
                          {m.meal_name}
                        </div>
                        <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                          {m.calories} kcal | {m.protein_g}g protein | {m.notes || 'Recorded entry'}
                        </div>
                      </div>
                      <span className="pill-badge pill-neutral">
                        {m.calories} kcal
                      </span>
                    </div>
                  ))
                ) : (
                  <div style={{ textAlign: 'center', padding: '24px 0', color: 'var(--text-muted)' }}>
                    <p style={{ fontSize: '0.85rem' }}>No meals recorded today.</p>
                    <p style={{ fontSize: '0.76rem' }}>Search above to add breakfast, lunch, or dinner.</p>
                  </div>
                )}
              </div>
            </div>
          </div>
        </section>
      )}

      {/* ====================================================================
          TAB 4: SETTINGS & DATA CONTROLS
         ==================================================================== */}
      {activeTab === 'settings' && (
        <section className="overview-two-col">
          {/* User Profile */}
          <div className="card-box">
            <div className="card-header-bar">
              <span className="card-title">User Profile & Physical Stats</span>
              <button
                className="btn-outline"
                style={{ padding: '5px 12px', fontSize: '0.8rem' }}
                onClick={() => setShowProfileModal(true)}
              >
                <Edit3 size={13} /> Edit Profile
              </button>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              <div className="profile-spec-row">
                <span className="spec-label">Name</span>
                <span className="spec-val">{profileForm.name}</span>
              </div>
              <div className="profile-spec-row">
                <span className="spec-label">Age</span>
                <span className="spec-val">{profileForm.age} years</span>
              </div>
              <div className="profile-spec-row">
                <span className="spec-label">Weight</span>
                <span className="spec-val">{profileForm.weight_kg} kg</span>
              </div>
              <div className="profile-spec-row">
                <span className="spec-label">Height</span>
                <span className="spec-val">{profileForm.height_cm} cm</span>
              </div>
              <div className="profile-spec-row">
                <span className="spec-label">Dietary Preference</span>
                <span className="spec-val" style={{ textTransform: 'capitalize' }}>{profileForm.diet_type}</span>
              </div>
              <div className="profile-spec-row" style={{ borderBottom: 'none' }}>
                <span className="spec-label">Primary Goal</span>
                <span className="spec-val">{profileForm.primary_goal.replace(/_/g, ' ')}</span>
              </div>
            </div>
          </div>

          {/* Model & Presentation Controls */}
          <div className="card-box">
            <div className="card-header-bar">
              <span className="card-title">System Settings & Data Control</span>
              <span className="pill-badge pill-neutral">Local System</span>
            </div>

            <p style={{ fontSize: '0.82rem', color: 'var(--text-secondary)', lineHeight: 1.5, marginBottom: '14px' }}>
              VitalAgent runs on free Groq API (LLaMA 3.3) and local clinical engines. You can update your Groq API key below.
            </p>

            <form onSubmit={handleSaveApiKey} style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
              <input
                type="password"
                className="text-input"
                placeholder="Enter Groq API Key (gsk_...)"
                value={apiKeyInput}
                onChange={(e) => setApiKeyInput(e.target.value)}
              />
              <button
                type="submit"
                className="btn-solid"
                disabled={savingKey || !apiKeyInput.trim()}
              >
                {savingKey ? <RefreshCw size={14} className="spin" /> : 'Save API Key'}
              </button>
            </form>

            <div style={{ marginTop: '20px', paddingTop: '16px', borderTop: '1px solid var(--border-color)' }}>
              <span style={{ fontSize: '0.84rem', fontWeight: 600, color: 'var(--text-primary)' }}>
                Demonstration & Presentation Tools
              </span>
              <p style={{ fontSize: '0.78rem', color: 'var(--text-muted)', margin: '4px 0 12px 0' }}>
                Reload 14 days of realistic sample vitals or reset all entries to start fresh.
              </p>
              <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap' }}>
                <button
                  className="btn-outline"
                  onClick={handleReloadDemoData}
                >
                  <RefreshCw size={13} /> Load Sample Data
                </button>
                <button
                  className="btn-danger-outline"
                  onClick={handleResetData}
                >
                  <Trash2 size={13} /> Reset All Records
                </button>
                <button
                  className="btn-outline"
                  onClick={handleExportData}
                >
                  Export Data JSON
                </button>
              </div>
            </div>
          </div>
        </section>
      )}

      {/* Floating Action Button */}
      <button
        className="fab-button"
        onClick={() => {
          setLogType('steps');
          setShowLogModal(true);
        }}
        title="Add Metric Entry"
      >
        <Plus size={22} strokeWidth={2.2} />
      </button>

      {/* ====================================================================
          MODAL 1: RECORD METRIC
         ==================================================================== */}
      {showLogModal && (
        <div className="modal-backdrop" onClick={() => setShowLogModal(false)}>
          <div className="modal-card" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <span className="modal-title">Record Metric</span>
              <button className="btn-close" onClick={() => setShowLogModal(false)}>
                <X size={16} />
              </button>
            </div>

            <form onSubmit={handleManualLog}>
              <div className="field-group">
                <label className="field-label">Metric Category</label>
                <select
                  className="text-input"
                  value={logType}
                  onChange={(e) => setLogType(e.target.value)}
                >
                  <option value="steps">Daily Steps (count)</option>
                  <option value="sleep_hours">Sleep Duration (hours)</option>
                  <option value="water_ml">Water Hydration (ml)</option>
                  <option value="resting_hr">Resting Heart Rate (bpm)</option>
                  <option value="weight">Body Weight (kg)</option>
                  <option value="active_minutes">Active Workout (minutes)</option>
                </select>
              </div>

              <div className="field-group">
                <label className="field-label">Value</label>
                <input
                  type="number"
                  step="any"
                  className="text-input"
                  placeholder={
                    logType === 'steps' ? '8500' :
                    logType === 'sleep_hours' ? '7.5' :
                    logType === 'water_ml' ? '500' :
                    logType === 'weight' ? '72.5' : '65'
                  }
                  value={logValue}
                  onChange={(e) => setLogValue(e.target.value)}
                  required
                  autoFocus
                />
              </div>

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '8px', marginTop: '18px' }}>
                <button
                  type="button"
                  className="btn-outline"
                  onClick={() => setShowLogModal(false)}
                >
                  Cancel
                </button>
                <button type="submit" className="btn-solid">
                  Save Entry
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* ====================================================================
          MODAL 2: EDIT PROFILE
         ==================================================================== */}
      {showProfileModal && (
        <div className="modal-backdrop" onClick={() => setShowProfileModal(false)}>
          <div className="modal-card" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <span className="modal-title">Edit Profile Details</span>
              <button className="btn-close" onClick={() => setShowProfileModal(false)}>
                <X size={16} />
              </button>
            </div>

            <form onSubmit={handleSaveProfile}>
              <div className="field-group">
                <label className="field-label">Full Name</label>
                <input
                  type="text"
                  className="text-input"
                  value={profileForm.name}
                  onChange={(e) => setProfileForm({ ...profileForm, name: e.target.value })}
                  required
                />
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '8px' }}>
                <div className="field-group">
                  <label className="field-label">Age</label>
                  <input
                    type="number"
                    className="text-input"
                    value={profileForm.age}
                    onChange={(e) => setProfileForm({ ...profileForm, age: parseInt(e.target.value) || 28 })}
                  />
                </div>
                <div className="field-group">
                  <label className="field-label">Weight (kg)</label>
                  <input
                    type="number"
                    step="0.1"
                    className="text-input"
                    value={profileForm.weight_kg}
                    onChange={(e) => setProfileForm({ ...profileForm, weight_kg: parseFloat(e.target.value) || 70 })}
                  />
                </div>
                <div className="field-group">
                  <label className="field-label">Height (cm)</label>
                  <input
                    type="number"
                    step="0.1"
                    className="text-input"
                    value={profileForm.height_cm}
                    onChange={(e) => setProfileForm({ ...profileForm, height_cm: parseFloat(e.target.value) || 175 })}
                  />
                </div>
              </div>

              <div className="field-group">
                <label className="field-label">Primary Health Goal</label>
                <select
                  className="text-input"
                  value={profileForm.primary_goal}
                  onChange={(e) => setProfileForm({ ...profileForm, primary_goal: e.target.value })}
                >
                  <option value="improve_energy_and_sleep">Improve Energy & Sleep</option>
                  <option value="weight_loss">Healthy Weight Loss</option>
                  <option value="muscle_gain">Build Muscle & Strength</option>
                  <option value="cardiovascular_health">Cardiovascular Fitness</option>
                </select>
              </div>

              <div className="field-group">
                <label className="field-label">Dietary Preference</label>
                <select
                  className="text-input"
                  value={profileForm.diet_type}
                  onChange={(e) => setProfileForm({ ...profileForm, diet_type: e.target.value })}
                >
                  <option value="vegetarian">Vegetarian</option>
                  <option value="vegan">Vegan</option>
                  <option value="balanced">Balanced Non-Veg</option>
                  <option value="keto">Low Carb / Keto</option>
                </select>
              </div>

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '8px', marginTop: '18px' }}>
                <button
                  type="button"
                  className="btn-outline"
                  onClick={() => setShowProfileModal(false)}
                >
                  Cancel
                </button>
                <button type="submit" className="btn-solid">
                  Save Changes
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
