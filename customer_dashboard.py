import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import random
from datetime import datetime, timedelta
from bson import ObjectId
from auth import db, navigate_to
import streamlit.components.v1 as components

# Enhanced button styling with brand color
st.markdown("""
<style>
    /* Primary button styling with brand color */
    div.stButton > button {
        background: #f43a09 !important;
        border: 2px solid #f43a09 !important;
        color: #ffffff !important;
        box-shadow: 0 4px 15px rgba(244, 58, 9, 0.3) !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
    }
    div.stButton > button:hover {
        background: #d83508 !important; /* slightly darker for hover */
        border-color: #d83508 !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(244, 58, 9, 0.4) !important;
    }
    div.stButton > button:active {
        transform: translateY(0px) !important;
        box-shadow: 0 2px 10px rgba(244, 58, 9, 0.3) !important;
    }
    /* Secondary button styling */
    div.stButton > button[kind="secondary"] {
        background: linear-gradient(135deg, #f0f0f0 0%, #e0e0e0 100%) !important;
        color: #333 !important;
        border: 2px solid #e0e0e0 !important;
    }
    div.stButton > button[kind="secondary"]:hover {
        background: linear-gradient(135deg, #e0e0e0 0%, #d0d0d0 100%) !important;
        border-color: #d0d0d0 !important;
    }
    
    /* Enhanced plan cards */
    .realistic-plan-card {
        background: linear-gradient(145deg, #ffffff 0%, #f8f9fa 100%);
        border-radius: 20px;
        padding: 2rem;
        margin: 1.5rem 0;
        box-shadow: 0 15px 35px rgba(0,0,0,0.1);
        border: 1px solid rgba(244, 58, 9, 0.2);
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    
    .realistic-plan-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: #f43a09;
    }
    
    .realistic-plan-card:hover {
        transform: translateY(-8px);
        box-shadow: 0 25px 50px rgba(244, 58, 9, 0.2);
        border-color: #f43a09;
    }
    
    .plan-badge {
        background: #f43a09;
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        display: inline-block;
        margin-bottom: 1rem;
    }
    
    .plan-price-large {
        font-size: 3rem;
        font-weight: 700;
        color: #f43a09;
        margin: 1rem 0;
    }
    
    .plan-feature-list {
        list-style: none;
        padding: 0;
    }
    
    .plan-feature-list li {
        padding: 0.5rem 0;
        border-bottom: 1px solid #f0f0f0;
        display: flex;
        align-items: center;
    }
    
    .plan-feature-list li:before {
        content: '✓';
        color: #28a745;
        font-weight: bold;
        margin-right: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# AI Prediction Functions
def predict_churn_risk(user_data):
    # Simulate churn prediction based on user behavior patterns
    factors = []

    # Days since last login (simulated)
    days_inactive = random.randint(0, 30)
    factors.append(days_inactive * 0.02)

    # Ticket frequency (simulated)
    ticket_count = len(list(db.tickets.find({"user_id": user_data.get("_id", ObjectId())})))
    factors.append(ticket_count * 0.1)

    # Plan satisfaction (simulated based on plan price)
    current_plan = get_user_current_plan(user_data.get("_id"))
    if current_plan:
        if current_plan['price'] < 40:
            factors.append(0.3)  # Higher churn for basic plans
        else:
            factors.append(0.1)

    # Random component for demo
    factors.append(random.uniform(0, 0.4))

    risk_score = min(sum(factors), 1.0)
    return risk_score

def get_plan_recommendations(user_data):
    # AI-based plan recommendation
    plans_cursor = db.plans.find({"active": True})
    plans = list(plans_cursor)  # Convert cursor to list to fix len() issue
    if not plans:
        return []

    # Simulate user preference scoring
    user_id = user_data.get("_id")
    current_plan = get_user_current_plan(user_id)

    scored_plans = []
    for plan in plans:
        score = 0

        # Price preference (simulated)
        if current_plan:
            price_diff = abs(plan['price'] - current_plan['price'])
            if price_diff < 20:
                score += 0.3
        else:
            if plan['price'] < 50:
                score += 0.3

        # Speed preference (simulated)
        if plan['speed'] >= 200:
            score += 0.3

        # Feature matching (simulated)
        if 'Streaming' in str(plan.get('features', [])):
            score += 0.2

        # Random component
        score += random.uniform(0, 0.2)

        scored_plans.append((plan, score))

    # Sort by score and return top 3
    scored_plans.sort(key=lambda x: x[1], reverse=True)
    return [plan for plan, score in scored_plans[:3]]

def get_user_current_plan(user_id):
    # Create a default plan for the user if none exists
    default_plan = {
        "_id": ObjectId(),
        "name": "Family Stream",
        "description": "Great for families who love streaming, gaming, and video calls. Supports 4-6 devices.",
        "speed": 200,
        "data_limit": "Unlimited",
        "price": 59.99,
        "features": ["200 Mbps download speed", "Unlimited data", "HD streaming optimization", "Gaming priority", "Advanced Wi-Fi router", "Parental controls"],
        "active": True
    }
    return default_plan

# Generate sample bills data
def get_user_bills(user_id):
    bills = []
    for i in range(6):  # Generate 6 months of bills
        bill_date = datetime.now() - timedelta(days=30*i)
        bills.append({
            "broadband_name": "BroadConnect Fiber",
            "plan_name": "Family Stream",
            "date": bill_date.strftime("%Y-%m-%d"),
            "amount": "₹59.99",
            "payment_method": random.choice(["Auto Pay", "UPI Pay", "Card Pay", "Bank Transfer"]),
            "status": random.choice(["Paid", "Pending", "Overdue"]) if i == 0 else "Paid"
        })
    return bills

# Render User Sidebar with new Payments and Bills button
def render_user_sidebar(user):
    with st.sidebar:
        st.markdown(f"""
        <div class="enhanced-sidebar">
            <div class="sidebar-header">
                <div class="sidebar-avatar">
                    {user["full_name"][0]}
                </div>
                <h3 class="sidebar-name">{user["full_name"]}</h3>
                <p class="sidebar-role">Customer</p>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")  # Add a separator

        # Dashboard button
        if st.button("🏠 Dashboard", key="user_dashboard", use_container_width=True):
            navigate_to("dashboard")

        # Browse Plans button
        if st.button("📋 Browse Plans", key="user_browse_plans", use_container_width=True):
            navigate_to("browse_plans")

        # Manage Plans button
        if st.button("🔄 Manage Plans", key="user_manage_plans", use_container_width=True):
            navigate_to("manage_plans")

        # NEW: Payments and Bills button
        if st.button("💳 Payments & Bills", key="user_payments_bills", use_container_width=True):
            navigate_to("payments_bills")

        # My Tickets button
        if st.button("🎫 My Tickets", key="user_my_tickets", use_container_width=True):
            navigate_to("my_tickets")

        # Usage Analytics button
        if st.button("📊 Usage Analytics", key="user_analytics", use_container_width=True):
            navigate_to("user_analytics")

        # NEW: Chat with AI Assistant with icon
        if st.button("🤖 Chat with AI Assistant", key="user_chat_ai", use_container_width=True):
            navigate_to("chat_ai")

        st.markdown("---")  # Add a separator

        # Logout button
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.user = None
            st.session_state.token = None
            navigate_to("home")

# Enhanced realistic plan display function
def display_realistic_plan(plan, is_recommended=False, is_current=False):
    with st.container():
        # Plan badge
        badge_text = "🏆 RECOMMENDED" if is_recommended else "✅ CURRENT PLAN" if is_current else "📡 AVAILABLE"
        badge_color = "#28a745" if is_current else "#f43a09" if is_recommended else "#6c757d"

        # Build features list HTML in Python so we can emit one block
        base_features = plan.get('features', ['High-speed internet', '24/7 customer support', 'Free installation'])
        extra_features = []
        if plan['price'] > 80:
            extra_features.extend(["Priority customer support", "Advanced security features", "Static IP address included"])
        elif plan['price'] > 50:
            extra_features.extend(["Enhanced streaming quality", "Gaming optimization"])
        all_features = base_features + extra_features
        features_items = "\n".join([f"<li>{f}</li>" for f in all_features])

        card_html = f"""
        <div class="realistic-plan-card">
            <div class="plan-badge" style="background: {badge_color};">{badge_text}</div>
            <h2 style="color: #333; margin-bottom: 0.5rem;">{plan['name']}</h2>
            <div class="plan-price-large">₹{plan['price']}<span style="font-size: 1rem; color: #333;">/month</span></div>

            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin: 1.5rem 0;">
                <div>
                    <strong style="color: #f43a09;">📶 Speed:</strong><br>
                    <span style="font-size: 1.2rem; font-weight: 600;">{plan['speed']} Mbps</span>
                </div>
                <div>
                    <strong style="color: #f43a09;">📊 Data:</strong><br>
                    <span style="font-size: 1.2rem; font-weight: 600;">{plan['data_limit']}</span>
                </div>
            </div>

            <div style="margin: 1.5rem 0;">
                <strong style="color: #f43a09;">📝 Description:</strong><br>
                <p style="color: #333; margin-top: 0.5rem;">{plan['description']}</p>
            </div>

            <div style="margin: 1.5rem 0;">
                <strong style="color: #f43a09;">✨ Features:</strong>
                <ul class="plan-feature-list" style="margin-top: 0.5rem;">
                    {features_items}
                </ul>
            </div>
        </div>
        """
        components.html(card_html, height=620, scrolling=False)

        # Action button
        if is_current:
            st.success("✅ This is your current plan")
        else:
            button_text = "🎯 Select Recommended Plan" if is_recommended else "📋 Choose This Plan"
            if st.button(button_text, key=f"select_{plan['_id']}", use_container_width=True):
                st.success(f"Great choice! You've selected the {plan['name']} plan.")
                st.info("🎉 Plan selection confirmed! Our team will contact you within 24 hours to complete the setup.")
                st.balloons()

# Enhanced plan card with shadow and better styling
def display_enhanced_plan_card(plan, category="", is_featured=False):
    # Create a simple card using only Streamlit components
    with st.container():
        # Category badge
        if category:
            category_icons = {
                "entertainment": "🎬",
                "data_unlimited": "📱",
                "talktime": "📞", 
                "truly_5g": "5G",
                "business": "💼"
            }
            icon = category_icons.get(category, "📋")
            st.markdown(f"**{icon} {category.replace('_', ' ').title()}**")
        
        # Featured badge
        if is_featured:
            st.markdown("**⭐ Featured Plan**")
        
        # Plan header with name and price
        col1, col2 = st.columns([2, 1])
        with col1:
            st.markdown(f"### {plan['name']}")
        with col2:
            st.markdown(f"## ₹{plan['price']}/mo")
        
        # Speed and Data in columns
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Speed", f"{plan['speed']} Mbps")
        with col2:
            st.metric("Data", plan['data_limit'])
        
        # Description
        st.markdown(f"**Description:** {plan['description'][:100]}...")
        
        # Features
        if plan.get('features'):
            st.markdown("**Key Features:**")
            for feature in plan['features'][:3]:
                st.markdown(f"• {feature}")
        
        # Action buttons
        col1, col2 = st.columns(2)
        with col1:
            if st.button(f"Choose Plan", key=f"choose_{plan['_id']}", use_container_width=True):
                st.success(f"Selected {plan['name']}!")
                st.balloons()
        with col2:
            if st.button(f"View Details", key=f"details_{plan['_id']}", use_container_width=True):
                st.info("Plan details will be shown here")
        
        # Add separator
        st.markdown("---")

# Legacy function for backward compatibility
def display_neat_plan_card(plan):
    display_enhanced_plan_card(plan)

def show_user_dashboard():
    if 'user' not in st.session_state or not st.session_state.user:
        navigate_to("home")
        return

    user = st.session_state.user
    render_user_sidebar(user)

    st.title("🎉 Welcome to Your Dashboard")
    st.markdown(f'<div style="background: linear-gradient(135deg, #f43a09 0%, #ff8a50 100%); color: white; padding: 1.5rem; border-radius: 15px; margin-bottom: 2rem; box-shadow: 0 10px 30px rgba(244, 58, 9, 0.3);">Hello {user["full_name"]}! 👋 Manage your broadband services and account here.</div>', unsafe_allow_html=True)

    # --- Start of Corrected Block for Two-Column Layout ---
    current_plan = get_user_current_plan(user.get('_id'))

    if current_plan:
        # Create a two-column layout
        col1, col2 = st.columns([2, 1])

        with col1:
            # --- Left Card: Your Current Plan ---
            features_html = ""
            if 'features' in current_plan:
                for feature in current_plan['features']:
                    features_html += f"<li>{feature}</li>"
            features_html += "<li>Enhanced streaming quality</li><li>Gaming optimization</li>"

            plan_card_html = f"""
            <div style="border: 1px solid #e0e0e0; border-radius: 8px; padding: 24px; box-shadow: 0 4px 15px rgba(0,0,0,0.05); font-family: sans-serif; height: 95%;">
                <div style="background-color: #28a745; color: white; padding: 8px 12px; border-radius: 4px; font-weight: bold; font-size: 14px; margin-bottom: 16px; display: inline-block;">
                    ✓ CURRENT PLAN
                </div>
                <h3 style="font-size: 28px; font-weight: bold; margin: 10px 0 0 0;">{current_plan['name']}</h3>
                <p style="font-size: 16px; color: #666; margin: 4px 0 24px 0;">₹{current_plan['price']}/month</p>
                <div style="display: flex; gap: 40px; margin-bottom: 24px;">
                    <div>
                        <span style="font-size: 14px; color: #555;">📊 <strong>Speed:</strong></span>
                        <p style="font-size: 20px; font-weight: bold; color: #333; margin: 4px 0;">{current_plan['speed']} Mbps</p>
                    </div>
                    <div>
                        <span style="font-size: 14px; color: #555;">📈 <strong>Data:</strong></span>
                        <p style="font-size: 20px; font-weight: bold; color: #333; margin: 4px 0;">{current_plan['data_limit']}</p>
                    </div>
                </div>
                <div style="margin-bottom: 24px;">
                    <p style="font-size: 16px; color: #555;"><strong>📝 Description:</strong></p>
                    <p style="font-size: 16px; color: #333; margin: 4px 0;">{current_plan['description']}</p>
                </div>
                <div>
                    <p style="font-size: 16px; color: #555;"><strong>✨ Features:</strong></p>
                    <ul style="list-style-type: disc; padding-left: 20px; margin: 4px 0; font-size: 16px; color: #333;">
                        {features_html}
                    </ul>
                </div>
            </div>
            """
            components.html(plan_card_html, height=520)

        with col2:
            # --- Right Card: This Month's Usage ---
            usage_percent = random.randint(55, 75)
            data_used_gb = (usage_percent / 100) * 200 # Assuming a 200GB base for calculation
            avg_daily = data_used_gb / 30
            days_remaining = 30 - datetime.now().day
            projected_usage = data_used_gb * 1.2

            usage_card_html = f"""
            <div style="border: 1px solid #e0e0e0; border-radius: 8px; padding: 24px; box-shadow: 0 4px 15px rgba(0,0,0,0.05); font-family: sans-serif; text-align: center; height: 95%;">
                <h3 style="font-size: 20px; color: #f43a09; margin: 0 0 16px 0;">
                    📊 This Month's Usage
                </h3>
                <div style="position: relative; width: 150px; height: 150px; margin: 1rem auto;">
                    <div style="width: 150px; height: 150px; border-radius: 50%; background: conic-gradient(#f43a09 0deg {usage_percent * 3.6}deg, #e9ecef {usage_percent * 3.6}deg 360deg); display: flex; align-items: center; justify-content: center;">
                        <div style="width: 120px; height: 120px; border-radius: 50%; background: white; display: flex; align-items: center; justify-content: center; font-weight: bold; font-size: 2rem; color: #f43a09;">
                            {usage_percent}%
                        </div>
                    </div>
                </div>
                <p style="margin-top: 1.5rem; margin-bottom: 0; color: #333; font-weight: 600;">Data Used</p>
                <p style="margin: 0; font-size: 1.2rem; color: #f43a09; font-weight: 600;">{data_used_gb:.1f} GB used</p>
                <div style="margin-top: 1.5rem; padding: 1rem; background: #f8f9fa; border-radius: 10px; text-align: left;">
                    <small style="color: #666; line-height: 1.8;">
                        📈 Average daily: {avg_daily:.1f} GB<br>
                        📅 Days remaining: {days_remaining}<br>
                        🎯 Projected usage: {projected_usage:.1f} GB
                    </small>
                </div>
            </div>
            """
            components.html(usage_card_html, height=520)
    # --- End of Corrected Block ---


    # AI Recommendations Section
    st.markdown("## 🤖 AI Recommendations for You")

    recommendations = get_plan_recommendations(user)
    if recommendations:
        top_recommendation = recommendations[0]
        display_realistic_plan(top_recommendation, is_recommended=True)


    # Recent Tickets with enhanced UI
    st.markdown("## 🎫 Your Recent Support Tickets")

    user_tickets = list(db.tickets.find({"user_id": user["_id"]}, sort=[("created_at", -1)], limit=3))

    if user_tickets:
        for ticket in user_tickets:
            components.html(f"""
            <div class="enhanced-card" style="padding: 1.5rem; margin-bottom: 1.5rem;">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                    <h4 style="margin: 0; color: #f43a09;">🎫 {ticket["subject"]}</h4>
                    <div>
                        <span class="status-badge status-{ticket['status'].lower().replace(' ', '-')}">{ticket["status"]}</span>
                        <span class="status-badge priority-{ticket['priority'].lower()}">{ticket["priority"]}</span>
                    </div>
                </div>
                <p style="margin: 0.5rem 0; color: #333; background: #f8f9fa; padding: 1rem; border-radius: 8px;">{ticket["description"][:150]}...</p>
                <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 1rem;">
                    <p style="margin: 0; font-size: 0.9rem; color: #888;">
                        📅 Created: {ticket["created_at"].strftime("%Y-%m-%d %H:%M")}
                    </p>
                    <small style="color: #f43a09; font-weight: 600;">
                        {'✅ Resolved' if ticket['status'] == 'Closed' else '🔄 In Progress' if ticket['status'] == 'In Progress' else '⏳ Pending'}
                    </small>
                </div>
            </div>
            """, height=250)

        if st.button("📋 View All Tickets", use_container_width=True):
            navigate_to("my_tickets")
    else:
        st.markdown("""
        <div class="enhanced-card" style="text-align: center; padding: 2rem;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">🎫</div>
            <h4>No Support Tickets</h4>
            <p>You haven't raised any support tickets yet. If you need help, feel free to contact us!</p>
        </div>
        """, unsafe_allow_html=True)

        if st.button("🆘 Raise a Ticket", type="primary", use_container_width=True):
            navigate_to("my_tickets")

    # Enhanced Quick Actions
    st.markdown("## ⚡ Quick Actions")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        if st.button("📋 Browse Plans", use_container_width=True):
            navigate_to("browse_plans")
    with col2:
        if st.button("🔄 Manage Plan", use_container_width=True):
            navigate_to("manage_plans")
    with col3:
        if st.button("💳 Payments", use_container_width=True):
            navigate_to("payments_bills")
    with col4:
        if st.button("📊 Usage Stats", use_container_width=True):
            navigate_to("user_analytics")

def show_browse_plans():
    if 'user' not in st.session_state or not st.session_state.user:
        navigate_to("home")
        return

    user = st.session_state.user
    render_user_sidebar(user)

    st.title("📋 Browse Our Plans")
    st.markdown('<div style="background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%); padding: 1.5rem; border-radius: 15px; margin-bottom: 2rem; border-left: 5px solid #2196f3;">Explore our enhanced broadband plans designed for modern connectivity needs.</div>', unsafe_allow_html=True)

    # --- Entertainment Plans ---
    st.markdown("## 🎬 Entertainment Plans")
    entertainment_plans = [
        {"_id": "ent_1", "name": "Stream Max", "description": "Perfect for streaming movies, shows, and gaming with unlimited entertainment data.", "speed": 200, "data_limit": "Unlimited", "price": 49.99, "features": ["Netflix, Prime Video, Disney+", "Gaming optimized", "4K streaming"]},
        {"_id": "ent_2", "name": "Entertainment Pro", "description": "Ultimate entertainment package with premium streaming services included.", "speed": 500, "data_limit": "Unlimited", "price": 79.99, "features": ["All streaming platforms", "Premium gaming", "8K streaming"]}
    ]
    cols = st.columns(2)
    for i, plan in enumerate(entertainment_plans):
        with cols[i % 2]:
            display_plan_card(plan, "Entertainment", "🎬", key_prefix="ent")

    st.markdown("<hr>", unsafe_allow_html=True)

    # --- Data Unlimited Plans ---
    st.markdown("## 📱 Data Unlimited Plans")
    data_unlimited_plans = [
        {"_id": "data_1", "name": "Data King", "description": "Truly unlimited data with no fair usage policy.", "speed": 100, "data_limit": "Unlimited", "price": 39.99, "features": ["No data caps", "24/7 unlimited", "Mobile hotspot"]},
        {"_id": "data_2", "name": "Data Emperor", "description": "Maximum data freedom with premium speeds.", "speed": 300, "data_limit": "Unlimited", "price": 69.99, "features": ["Unlimited everything", "Premium speeds", "Family sharing"]}
    ]
    cols = st.columns(2)
    for i, plan in enumerate(data_unlimited_plans):
        with cols[i % 2]:
            display_plan_card(plan, "Data Unlimited", "📱", key_prefix="data")

    st.markdown("<hr>", unsafe_allow_html=True)

    # --- Talktime Plans ---
    st.markdown("## 📞 Talktime Plans")
    talktime_plans = [
        {"_id": "talk_1", "name": "Talk Unlimited", "description": "Unlimited voice calls with crystal clear quality.", "speed": 50, "data_limit": "100 GB", "price": 29.99, "features": ["Unlimited calls", "HD voice quality", "Voicemail"]},
        {"_id": "talk_2", "name": "Talk Premium", "description": "Premium calling experience with international benefits.", "speed": 100, "data_limit": "200 GB", "price": 49.99, "features": ["Unlimited local & international calls", "Conference calls", "Call recording"]}
    ]
    cols = st.columns(2)
    for i, plan in enumerate(talktime_plans):
        with cols[i % 2]:
            display_plan_card(plan, "Talktime", "📞", key_prefix="talk")

    st.markdown("<hr>", unsafe_allow_html=True)
    
    # --- 5G Plans ---
    st.markdown("## ⚡ Truly 5G Plans")
    truly_5g_plans = [
        {"_id": "5g_1", "name": "5G Lightning", "description": "Experience the power of true 5G with ultra-fast speeds.", "speed": 1000, "data_limit": "Unlimited", "price": 99.99, "features": ["True 5G speeds", "Ultra-low latency", "IoT ready"]},
        {"_id": "5g_2", "name": "5G Thunder", "description": "Maximum 5G performance for power users.", "speed": 2000, "data_limit": "Unlimited", "price": 149.99, "features": ["Maximum 5G speeds", "Enterprise grade", "Dedicated bandwidth"]}
    ]
    cols = st.columns(2)
    for i, plan in enumerate(truly_5g_plans):
        with cols[i % 2]:
            display_plan_card(plan, "Truly 5G", "⚡", key_prefix="5g")
            
    st.markdown("<hr>", unsafe_allow_html=True)

    # --- Business Plans ---
    st.markdown("## 💼 Business Plans")
    business_plans = [
        {"_id": "biz_1", "name": "Business Starter", "description": "Professional connectivity for small businesses.", "speed": 200, "data_limit": "500 GB", "price": 89.99, "features": ["Business support", "Static IP", "VPN access"]},
        {"_id": "biz_2", "name": "Business Elite", "description": "Enterprise-grade connectivity with maximum reliability.", "speed": 1000, "data_limit": "Unlimited", "price": 199.99, "features": ["SLA guarantee", "Dedicated support", "Network monitoring"]}
    ]
    cols = st.columns(2)
    for i, plan in enumerate(business_plans):
        with cols[i % 2]:
            display_plan_card(plan, "Business", "💼", key_prefix="biz")
# New function to display plans in the desired card format
def display_plan_card(plan, category_name, category_icon, key_prefix):
    # Prepare the features list for HTML
    features_html = ""
    if plan.get('features'):
        for feature in plan['features']:
            features_html += f"<li style='margin-bottom: 4px;'>{feature}</li>"

    # HTML for the card, styled to match your screenshot
    card_html = f"""
    <div style="border: 1px solid #e0e0e0; border-radius: 8px; padding: 24px; font-family: sans-serif; height: 500px; display: flex; flex-direction: column; justify-content: space-between;">
        <div>
            <p style="font-size: 14px; color: #555;">{category_icon} {category_name}</p>
            <div style="display: flex; justify-content: space-between; align-items: flex-start;">
                <h3 style="font-size: 24px; font-weight: bold; margin: 0;">{plan['name']}</h3>
                <p style="font-size: 20px; color: #333; margin: 0; font-weight: bold;">₹{plan['price']}/mo</p>
            </div>
            <hr style="border: none; border-top: 1px solid #eee; margin: 24px 0;">
            <div style="display: flex; gap: 40px; margin-bottom: 24px;">
                <div>
                    <span style="font-size: 14px; color: #555;">📊 <strong>Speed:</strong></span>
                    <p style="font-size: 18px; font-weight: bold; color: #333; margin: 4px 0;">{plan['speed']} Mbps</p>
                </div>
                <div>
                    <span style="font-size: 14px; color: #555;">📈 <strong>Data:</strong></span>
                    <p style="font-size: 18px; font-weight: bold; color: #333; margin: 4px 0;">{plan['data_limit']}</p>
                </div>
            </div>
            <div style="margin-bottom: 24px;">
                <p style="font-size: 14px; color: #555;"><strong>📝 Description:</strong></p>
                <p style="font-size: 14px; color: #333; margin: 4px 0;">{plan['description']}</p>
            </div>
            <div>
                <p style="font-size: 14px; color: #555;"><strong>✨ Features:</strong></p>
                <ul style="list-style-type: disc; padding-left: 20px; margin: 4px 0; font-size: 14px; color: #333;">
                    {features_html}
                </ul>
            </div>
        </div>
    </div>
    """
    components.html(card_html, height=520)

    # Render buttons below the HTML card
    c1, c2 = st.columns(2)
    with c1:
        if st.button("Choose Plan", key=f"choose_{key_prefix}_{plan.get('_id', plan['name'])}", use_container_width=True):
            st.success(f"Selected {plan['name']}!")
            st.balloons()
    with c2:
        if st.button("View Details", key=f"details_{key_prefix}_{plan.get('_id', plan['name'])}", use_container_width=True, type="secondary"):
            st.info(f"Showing details for {plan['name']}.")
# NEW: Payments and Bills Page
def show_payments_bills():
    if 'user' not in st.session_state or not st.session_state.user:
        navigate_to("home")
        return

    user = st.session_state.user
    render_user_sidebar(user)

    st.title("💳 Payments & Bills")
    st.markdown('<div style="background: linear-gradient(135deg, #e8f5e8 0%, #c8e6c9 100%); padding: 1.5rem; border-radius: 15px; margin-bottom: 2rem; border-left: 5px solid #4caf50;">Manage your payments and view billing history.</div>', unsafe_allow_html=True)

    # Tabs for Payments and Bills
    tab1, tab2 = st.tabs(["💳 Payment Methods", "📄 Bills History"])

    with tab1:
        st.markdown("### 💳 Choose Your Payment Method")
        
        # Payment method selection
        payment_methods = [
            {
                "name": "Auto Pay",
                "icon": "🔄",
                "description": "Automatic monthly payments from your bank account",
                "benefits": ["Never miss a payment", "5% discount on monthly bills", "Hassle-free experience"]
            },
            {
                "name": "UPI Pay",
                "icon": "📱",
                "description": "Pay instantly using UPI apps like GPay, PhonePe, Paytm",
                "benefits": ["Instant payments", "Secure transactions", "No additional charges"]
            },
            {
                "name": "Card Pay",
                "icon": "💳",
                "description": "Pay using your credit or debit card",
                "benefits": ["Flexible payment dates", "Earn reward points", "International cards accepted"]
            }
        ]

        # Initialize selected payment method in session state
        if 'selected_payment_method' not in st.session_state:
            st.session_state.selected_payment_method = None

        for method in payment_methods:
            selected = st.session_state.selected_payment_method == method["name"]
            card_class = "payment-method-card selected" if selected else "payment-method-card"
            
            st.markdown(f"""
            <div class="{card_class}" onclick="selectPaymentMethod('{method['name']}')">
                <div style="display: flex; align-items: center; margin-bottom: 1rem;">
                    <div style="font-size: 2rem; margin-right: 1rem;">{method['icon']}</div>
                    <div>
                        <h3 style="margin: 0; color: #333;">{method['name']}</h3>
                        <p style="margin: 0; color: #666; font-size: 0.9rem;">{method['description']}</p>
                    </div>
                </div>
                <div style="margin-left: 3rem;">
                    <strong style="color: #f43a09;">Benefits:</strong>
                    <ul style="margin: 0.5rem 0; color: #666;">
            """, unsafe_allow_html=True)
            
            for benefit in method['benefits']:
                st.markdown(f"<li>{benefit}</li>", unsafe_allow_html=True)
            
            st.markdown("</ul></div></div>", unsafe_allow_html=True)
            
            # Button to select payment method
            if st.button(f"Select {method['name']}", key=f"select_{method['name']}", use_container_width=True):
                st.session_state.selected_payment_method = method['name']
                st.success(f"✅ {method['name']} selected as your payment method!")
                
                # Show setup instructions based on selected method
                if method['name'] == "Auto Pay":
                    st.info("📋 To set up Auto Pay, please provide your bank account details. Our team will contact you within 24 hours.")
                elif method['name'] == "UPI Pay":
                    st.info("📱 UPI payments are now enabled. You'll receive a payment link via SMS for your next bill.")
                elif method['name'] == "Card Pay":
                    st.info("💳 Card payments are enabled. You can save your card details for faster checkout.")
                
                st.balloons()

    with tab2:
        st.markdown("### 📄 Your Billing History")
        
        # Get user bills
        bills = get_user_bills(user.get('_id'))
        
        if bills:
            # Create bills dataframe
            df = pd.DataFrame(bills)
            
            # Style the dataframe
            st.markdown("#### 📊 Recent Bills")
            
            # Display bills in a nice table format
            for bill in bills:
                status_color = "#28a745" if bill['status'] == "Paid" else "#ffc107" if bill['status'] == "Pending" else "#dc3545"
                
                st.markdown(f"""
                <div class="enhanced-card" style="padding: 1.5rem; margin-bottom: 1rem;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <h4 style="margin: 0; color: #f43a09;">{bill['broadband_name']}</h4>
                            <p style="margin: 0; color: #666;">{bill['plan_name']} • {bill['date']}</p>
                        </div>
                        <div style="text-align: right;">
                            <div style="font-size: 1.5rem; font-weight: bold; color: #333; margin-bottom: 0.5rem;">{bill['amount']}</div>
                            <span style="background: {status_color}; color: white; padding: 0.25rem 0.75rem; border-radius: 15px; font-size: 0.8rem; font-weight: 600;">
                                {bill['status']}
                            </span>
                        </div>
                    </div>
                    <div style="margin-top: 1rem; padding-top: 1rem; border-top: 1px solid #f0f0f0;">
                        <small style="color: #666;">
                            <strong>Payment Method:</strong> {bill['payment_method']}
                        </small>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            
            # Download bills option
            if st.button("📥 Download All Bills", use_container_width=True):
                st.success("📧 Bills have been sent to your registered email address!")
        else:
            st.info("📄 No billing history available yet.")

# NEW: Chat with AI Assistant Page
def show_chat_ai():
    if 'user' not in st.session_state or not st.session_state.user:
        navigate_to("home")
        return

    user = st.session_state.user
    render_user_sidebar(user)

    st.title("🤖 Chat with AI Assistant")
    st.markdown('<div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 1.5rem; border-radius: 15px; margin-bottom: 2rem; box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);">Get instant help with our AI-powered customer support assistant.</div>', unsafe_allow_html=True)

    # Initialize chat messages in session state
    if 'ai_chat_messages' not in st.session_state:
        st.session_state.ai_chat_messages = [
            {
                "role": "assistant",
                "content": f"Hello {user['full_name']}! 👋 I'm your BroadConnect AI Assistant. I can help you with:\n\n• Plan information and upgrades\n• Billing and payment queries\n• Technical support\n• Account management\n• Service issues\n\nHow can I assist you today?"
            }
        ]

    # Display chat messages
    for message in st.session_state.ai_chat_messages:
        if message["role"] == "user":
            st.markdown(f"""
            <div style="display: flex; justify-content: flex-end; margin: 1rem 0;">
                <div style="background: linear-gradient(135deg, #f43a09 0%, #ff8a50 100%); color: white; padding: 1rem; border-radius: 18px; max-width: 70%; box-shadow: 0 4px 12px rgba(244, 58, 9, 0.3);">
                    {message['content']}
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div style="display: flex; justify-content: flex-start; margin: 1rem 0;">
                <div style="background: white; border: 2px solid #f0f0f0; padding: 1rem; border-radius: 18px; max-width: 70%; box-shadow: 0 4px 12px rgba(0,0,0,0.1);">
                    <div style="display: flex; align-items: center; margin-bottom: 0.5rem;">
                        <span style="font-size: 1.5rem; margin-right: 0.5rem;">🤖</span>
                        <strong style="color: #f43a09;">BroadConnect Assistant</strong>
                    </div>
                    {message['content']}
                </div>
            </div>
            """, unsafe_allow_html=True)

    # Quick action buttons
    st.markdown("### 🚀 Quick Actions")
    col1, col2, col3, col4 = st.columns(4)

    quick_actions = [
        ("📋 Plan Info", "Tell me about available plans"),
        ("💰 Billing Help", "I have a billing question"),
        ("🔧 Technical Support", "I'm having technical issues"),
        ("📞 Contact Support", "How can I contact human support?")
    ]

    for i, (button_text, message_text) in enumerate(quick_actions):
        with [col1, col2, col3, col4][i]:
            if st.button(button_text, key=f"quick_action_{i}", use_container_width=True):
                # Add user message
                st.session_state.ai_chat_messages.append({
                    "role": "user",
                    "content": message_text
                })
                
                # Generate AI response (simplified)
                ai_responses = {
                    "Tell me about available plans": "We offer 4 main plans:\n\n🌟 **Starter Connect** - ₹29.99/month, 50 Mbps\n🌟 **Family Stream** - ₹59.99/month, 200 Mbps\n🌟 **Power User Pro** - ₹89.99/month, 500 Mbps\n🌟 **Business Elite** - ₹129.99/month, 1000 Mbps\n\nAll plans include free installation and 24/7 support. Would you like details about any specific plan?",
                    "I have a billing question": "I'm here to help with billing questions! You can:\n\n• View your bills in the 'Payments & Bills' section\n• Set up Auto Pay for 5% discount\n• Update payment methods\n• Download bill history\n\nWhat specific billing question do you have?",
                    "I'm having technical issues": "I'm sorry to hear you're experiencing issues. Let me help:\n\n🔧 **Common fixes:**\n• Restart your router (unplug for 30 seconds)\n• Check all cable connections\n• Run a speed test\n\n📞 **Need more help?**\nCreate a support ticket in 'My Tickets' section for priority assistance.\n\nWhat specific issue are you facing?",
                    "How can I contact human support?": "You can reach our human support team through:\n\n🎫 **Support Tickets** - Create one in 'My Tickets' (fastest response)\n📧 **Email** - support@broadconnect.com\n📞 **Phone** - 1-800-BROADCONNECT\n💬 **Live Chat** - Available 24/7 on our website\n\nFor urgent issues, I recommend creating a support ticket for priority handling!"
                }
                
                response = ai_responses.get(message_text, "I understand you need help with that. Could you please provide more details so I can assist you better?")
                
                st.session_state.ai_chat_messages.append({
                    "role": "assistant",
                    "content": response
                })
                
                st.rerun()

    # Chat input
    st.markdown("---")
    with st.form("ai_chat_form", clear_on_submit=True):
        user_input = st.text_area("💬 Type your message here...", height=100, placeholder="Ask me anything about your BroadConnect service...")
        
        col1, col2 = st.columns([3, 1])
        with col1:
            submit_button = st.form_submit_button("Send Message 📤", use_container_width=True, type="primary")
        with col2:
            clear_button = st.form_submit_button("Clear Chat 🗑️", use_container_width=True)
        
        if submit_button and user_input.strip():
            # Add user message
            st.session_state.ai_chat_messages.append({
                "role": "user",
                "content": user_input
            })
            
            # Simple AI response logic
            response = "Thank you for your message! I'm processing your request and will provide a helpful response. For complex issues, please create a support ticket for detailed assistance from our technical team."
            
            # Add some basic keyword responses
            user_input_lower = user_input.lower()
            if any(word in user_input_lower for word in ['plan', 'upgrade', 'price', 'cost']):
                response = "I'd be happy to help with plan information! You can view all available plans in the 'Browse Plans' section. Would you like me to recommend a plan based on your usage needs?"
            elif any(word in user_input_lower for word in ['bill', 'payment', 'charge', 'money']):
                response = "For billing questions, please check the 'Payments & Bills' section where you can view your billing history, update payment methods, and set up Auto Pay for discounts."
            elif any(word in user_input_lower for word in ['slow', 'speed', 'internet', 'connection']):
                response = "For speed or connection issues, try restarting your router first. If the problem persists, please create a support ticket with details about the issue for our technical team to assist you."
            
            st.session_state.ai_chat_messages.append({
                "role": "assistant",
                "content": response
            })
            
            st.rerun()
        
        if clear_button:
            st.session_state.ai_chat_messages = [
                {
                    "role": "assistant",
                    "content": f"Hello {user['full_name']}! 👋 I'm your BroadConnect AI Assistant. How can I help you today?"
                }
            ]
            st.rerun()

def show_manage_plans():
    if 'user' not in st.session_state or not st.session_state.user:
        navigate_to("home")
        return

    user = st.session_state.user
    render_user_sidebar(user)

    st.title("🔄 Manage Your Subscription")
    st.markdown('<div style="background: linear-gradient(135deg, #f0f8ff 0%, #e6f3ff 100%); padding: 1.5rem; border-radius: 15px; margin-bottom: 2rem; border-left: 5px solid #007bff;">Upgrade, downgrade, or modify your current broadband plan with enhanced features.</div>', unsafe_allow_html=True)

    current_plan = get_user_current_plan(user.get('_id'))
    all_plans_cursor = db.plans.find({"active": True})
    all_plans = list(all_plans_cursor)  # Convert cursor to list

    if not current_plan:
        st.warning("⚠️ You don't have an active plan. Please select a plan from our available options.")
        if st.button("🚀 Browse Plans", type="primary"):
            navigate_to("browse_plans")
        return

    # Current Plan Overview with enhanced display
    st.markdown("## 📡 Your Current Plan")
    display_realistic_plan(current_plan, is_current=True)

    # Enhanced Plan Management Options
    tab1, tab2, tab3, tab4 = st.tabs(["⬆️ Upgrade Options", "⬇️ Downgrade Options", "📊 Plan Comparison", "🎯 Add-Ons"])

    with tab1:
        st.markdown("### 🚀 Available Upgrades")
        upgrade_plans = [p for p in all_plans if p['price'] > current_plan['price']]

        if upgrade_plans:
            st.info("💡 Upgrades take effect immediately with prorated billing for the current month.")

            for plan in upgrade_plans:
                price_diff = plan['price'] - current_plan['price']
                speed_increase = plan['speed'] - current_plan['speed']

                # --- Start of Corrected Block for Upgrades ---
                # Using components.html for robust rendering and removed emojis from the f-string
                upgrade_html = f"""
                <div class="realistic-plan-card" style="border-left: 4px solid #28a745;">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                        <div>
                            <h3 style="color: #28a745; margin: 0;">Upgrade to {plan["name"]}</h3>
                            <p style="color: #666; margin: 0;">+{speed_increase} Mbps faster • +₹{price_diff:.2f}/month</p>
                        </div>
                        <div style="text-align: right;">
                            <div class="plan-price-large" style="font-size: 2rem; margin: 0;">₹{plan["price"]}/mo</div>
                        </div>
                    </div>

                    <div style="background: #f8f9fa; padding: 1rem; border-radius: 8px; margin: 1rem 0;">
                        <strong>Upgrade Benefits:</strong>
                        <ul style="margin: 0.5rem 0; padding-left: 20px;">
                            <li>{speed_increase} Mbps speed increase</li>
                            <li>Better performance for streaming and gaming</li>
                            <li>Instant activation (no technician visit needed)</li>
                            <li>Prorated billing - pay only for remaining days</li>
                        </ul>
                    </div>
                </div>
                """
                components.html(upgrade_html, height=250)
                # --- End of Corrected Block for Upgrades ---

                col1, col2 = st.columns([1,2])
                with col1:
                    if st.button(f"Upgrade to {plan['name']}", key=f"upgrade_{plan['_id']}", type="primary"):
                        st.success(f"🎉 Upgrade request submitted! You'll be switched to {plan['name']} plan within 2 hours.")
                        st.info("📧 Confirmation email sent with upgrade details and new billing information.")
                        st.balloons()

                with col2:
                    st.markdown(f"<small style='color: #666; font-style: italic;'>✨ Instant upgrade • No installation required • Prorated billing</small>", unsafe_allow_html=True)
        else:
            st.success("🏆 You're already on our highest tier plan! No upgrades available.")
            st.info("💡 Consider our premium add-ons for enhanced features.")

    with tab2:
        st.markdown("### ⬇️ Downgrade Options")
        downgrade_plans = [p for p in all_plans if p['price'] < current_plan['price']]

        if downgrade_plans:
            st.warning("⚠️ Note: Downgrades take effect at the start of your next billing cycle to ensure you get full value from your current plan.")

            for plan in downgrade_plans:
                price_diff = current_plan['price'] - plan['price']
                speed_decrease = current_plan['speed'] - plan['speed']

                # --- Start of Corrected Block for Downgrades ---
                # Using components.html for robust rendering and removed emojis from the f-string
                downgrade_html = f"""
                <div class="realistic-plan-card" style="border-left: 4px solid #ffc107;">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                        <div>
                            <h3 style="color: #ffc107; margin: 0;">Downgrade to {plan["name"]}</h3>
                            <p style="color: #666; margin: 0;">-{speed_decrease} Mbps • Save ₹{price_diff:.2f}/month</p>
                        </div>
                        <div style="text-align: right;">
                            <div class="plan-price-large" style="font-size: 2rem; margin: 0;">₹{plan["price"]}/mo</div>
                        </div>
                    </div>

                    <div style="background: #fff3cd; padding: 1rem; border-radius: 8px; margin: 1rem 0; border-left: 4px solid #ffc107;">
                        <strong>Monthly Savings:</strong>
                        <ul style="margin: 0.5rem 0; padding-left: 20px;">
                            <li>Save ₹{price_diff:.2f} per month</li>
                            <li>Change effective from next billing cycle</li>
                            <li>Can upgrade again anytime</li>
                            <li>Keep same customer support level</li>
                        </ul>
                    </div>
                </div>
                """
                components.html(downgrade_html, height=250)
                # --- End of Corrected Block for Downgrades ---

                if st.button(f"Downgrade to {plan['name']}", key=f"downgrade_{plan['_id']}"):
                    st.success(f"✅ Downgrade request submitted! You'll be switched to {plan['name']} plan at the start of your next billing cycle.")
                    st.info(f"💰 You'll save ₹{price_diff:.2f} per month starting from your next bill.")
        else:
            st.info("ℹ️ You're already on our most basic plan. No downgrades available.")
            
    with tab3:
        st.markdown("### 📊 Detailed Plan Comparison")

        # Enhanced comparison table
        comparison_plans = [current_plan] + [p for p in all_plans if p.get('_id') != current_plan.get('_id')]

        # Create a comprehensive comparison
        comparison_data = []
        for plan in comparison_plans:
            is_current = plan.get('_id') == current_plan.get('_id')
            comparison_data.append({
                'Plan': f"{plan['name']} {'(Current)' if is_current else ''}",
                'Monthly Price': f"₹{plan['price']}",
                'Download Speed': f"{plan['speed']} Mbps",
                'Data Allowance': plan['data_limit'],
                'Setup Fee': 'Free',
                'Contract': 'No Contract',
                'Support': '24/7',
                'Installation': 'Professional',
                'Warranty': '1 Year Equipment'
            })

        df = pd.DataFrame(comparison_data)
        st.dataframe(df, use_container_width=True)

        # Speed comparison chart
        st.markdown("#### 📈 Speed Comparison")
        plan_names = [p['name'] for p in comparison_plans]
        plan_speeds = [p['speed'] for p in comparison_plans]

        fig = go.Figure(data=[
            go.Bar(
                x=plan_names,
                y=plan_speeds,
                marker_color=['#f43a09' if p.get('_id') == current_plan.get('_id') else '#667eea' for p in comparison_plans]
            )
        ])

        fig.update_layout(
            title='Speed Comparison Across Plans',
            xaxis_title='Plan',
            yaxis_title='Speed (Mbps)',
            height=400
        )

        st.plotly_chart(fig, use_container_width=True)

    with tab4:
        st.markdown("### 🎯 Premium Add-Ons")
        st.markdown("Enhance your current plan with these premium features:")

        addons = [
            {
                "name": "🛡️ Advanced Security Suite",
                "description": "Complete protection with antivirus, firewall, and VPN",
                "price": 9.99,
                "features": ["Real-time threat protection", "Secure VPN access", "Identity theft protection"]
            },
            {
                "name": "📺 Premium Streaming Package",
                "description": "Optimized for 4K streaming with priority bandwidth",
                "price": 14.99,
                "features": ["4K streaming optimization", "Zero buffering guarantee", "Multiple device support"]
            },
            {
                "name": "🎮 Gaming Accelerator",
                "description": "Ultra-low latency for competitive gaming",
                "price": 12.99,
                "features": ["Gaming traffic prioritization", "Reduced ping times", "DDoS protection"]
            },
            {
                "name": "☁️ Cloud Backup Pro",
                "description": "Unlimited cloud storage for all your devices",
                "price": 7.99,
                "features": ["Unlimited cloud storage", "Automatic backups", "File versioning"]
            }
        ]

        for addon in addons:
            st.markdown(f"""
            <div class="realistic-plan-card" style="margin: 1rem 0;">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div style="flex: 1;">
                        <h4 style="color: #f43a09; margin: 0;">{addon['name']}</h4>
                        <p style="color: #666; margin: 0.5rem 0;">{addon['description']}</p>
                        <ul style="margin: 0; padding-left: 1rem;">
            """, unsafe_allow_html=True)

            for feature in addon['features']:
                st.markdown(f"<li style='color: #666;'>{feature}</li>", unsafe_allow_html=True)

            st.markdown(f"""
                        </ul>
                    </div>
                    <div style="text-align: right; margin-left: 2rem;">
                        <div style="font-size: 1.5rem; font-weight: bold; color: #f43a09;">₹{addon['price']}/mo</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            if st.button(f"Add {addon['name']}", key=f"addon_{addon['name']}", use_container_width=True):
                st.success(f"✅ {addon['name']} added to your plan! This will be reflected in your next bill.")

    # Account Actions
    st.markdown("---")
    st.markdown("## 🔧 Account Actions")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("⏸️ Pause Service", use_container_width=True):
            st.info("Service can be paused for up to 3 months. Contact support to arrange this.")

    with col2:
        if st.button("🚚 Transfer Service", use_container_width=True):
            st.info("Moving? We can transfer your service to your new address. Contact support for assistance.")

    with col3:
        if st.button("❌ Cancel Service", use_container_width=True, type="secondary"):
            st.warning("Sorry to see you go! Contact support to cancel your service. Note: Cancellation takes effect at the end of your current billing cycle.")

def show_my_tickets():
    if 'user' not in st.session_state or not st.session_state.user:
        navigate_to("home")
        return

    user = st.session_state.user
    render_user_sidebar(user)

    st.title("🎫 Enhanced Support Center")
    st.markdown('<div style="background: linear-gradient(135deg, #fff3cd 0%, #ffeaa7 100%); padding: 1.5rem; border-radius: 15px; margin-bottom: 2rem; border-left: 5px solid #ffc107;">Get help with your broadband service or raise new support tickets with improved features.</div>', unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["🎫 My Tickets", "➕ Raise New Ticket", "💬 Live Chat"])

    with tab1:
        st.markdown("### 📋 Your Support Tickets")

        # Enhanced filter options
        col1, col2, col3 = st.columns(3)
        with col1:
            status_filter = st.selectbox("Filter by Status", ["All", "Open", "In Progress", "Closed"])
        with col2:
            sort_order = st.selectbox("Sort by", ["Newest First", "Oldest First", "Priority"])
        with col3:
            date_filter = st.selectbox("Date Range", ["All Time", "Last 7 Days", "Last 30 Days", "Last 90 Days"])

        # Fetch user tickets
        query = {"user_id": user["_id"]}
        if status_filter != "All":
            query["status"] = status_filter

        # Date filtering
        if date_filter != "All Time":
            days = {"Last 7 Days": 7, "Last 30 Days": 30, "Last 90 Days": 90}[date_filter]
            query["created_at"] = {"₹gte": datetime.utcnow() - timedelta(days=days)}

        sort_direction = -1 if sort_order == "Newest First" else 1 if sort_order == "Oldest First" else [("priority", -1), ("created_at", -1)]
        tickets_cursor = db.tickets.find(query, sort=[("created_at", sort_direction)] if sort_order != "Priority" else sort_direction)
        tickets = list(tickets_cursor)  # Convert cursor to list

        if tickets:
            st.markdown(f"**📊 Found {len(tickets)} ticket(s)**")

            for ticket in tickets:
                days_old = (datetime.utcnow() - ticket['created_at']).days

                # --- Start of Corrected Block ---
                # Using st.components.v1.html for robust HTML rendering
                ticket_html = f"""
                <div class="enhanced-card" style="padding: 1.5rem; margin-bottom: 1.5rem; border-left: 5px solid #f43a09;">
                    <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 1rem;">
                        <div style="flex: 1;">
                            <h4 style="margin: 0; color: #f43a09;">🎫 {ticket["subject"]}</h4>
                            <p style="margin: 0; color: #666; font-size: 0.9rem;">
                                Ticket ID: {str(ticket["_id"])[:8]} • Created {days_old} day(s) ago
                            </p>
                        </div>
                        <div style="text-align: right;">
                            <span class="status-badge status-{ticket['status'].lower().replace(' ', '-')}">{ticket["status"]}</span>
                            <span class="status-badge priority-{ticket['priority'].lower()}">{ticket["priority"]}</span>
                        </div>
                    </div>

                    <div style="background: #f8f9fa; padding: 1rem; border-radius: 8px; margin: 1rem 0;">
                        <strong>Description:</strong><br>
                        {ticket["description"]}
                    </div>

                    <div style="display: flex; justify-content: space-between; align-items: center; font-size: 0.9rem; color: #666;">
                        <div>
                            <strong>Created:</strong> {ticket["created_at"].strftime("%Y-%m-%d %H:%M")}<br>
                            <strong>Last Updated:</strong> {ticket["updated_at"].strftime("%Y-%m-%d %H:%M")}
                        </div>
                        <div style="text-align: right;">
                            <strong>Contact Method:</strong> {ticket.get("contact_method", "Email")}<br>
                            <strong>Urgency:</strong> {ticket.get("urgency", "Standard")}
                        </div>
                    </div>
                    
                    <div style="background: #fff3cd; padding: 1rem; border-radius: 8px; margin-top: 1rem;">
                        <strong>Status:</strong> Waiting for admin response...
                    </div>
                </div>
                """
                components.html(ticket_html, height=350)
                # --- End of Corrected Block ---
        else:
            st.markdown("""
            <div class="enhanced-card" style="text-align: center; padding: 3rem;">
                <div style="font-size: 4rem; margin-bottom: 1rem;">🎫</div>
                <h3>No Support Tickets</h3>
                <p>You haven't raised any support tickets yet. If you need help, feel free to create one!</p>
            </div>
            """, unsafe_allow_html=True)

    with tab2:
        st.markdown("### ➕ Raise New Support Ticket")

        with st.form("raise_ticket_form", clear_on_submit=True):
            col1, col2 = st.columns(2)

            with col1:
                category = st.selectbox("📂 Category", [
                    "Technical Issue",
                    "Billing Question",
                    "Service Installation",
                    "Speed/Performance",
                    "Equipment Problem",
                    "Account Management",
                    "General Inquiry"
                ])

                priority = st.selectbox("⚠️ Priority", [
                    "Low - General question or minor issue",
                    "Medium - Moderate impact on service",
                    "High - Service disruption or urgent issue"
                ])

            with col2:
                contact_method = st.selectbox("📞 Preferred Contact", [
                    "Email",
                    "Phone",
                    "SMS",
                    "No preference"
                ])

                urgency = st.selectbox("⏰ When do you need this resolved?", [
                    "Within 24 hours",
                    "Within 2-3 days",
                    "Within a week",
                    "No specific timeframe"
                ])

            subject = st.text_input("📝 Subject", placeholder="Brief description of your issue")

            description = st.text_area(
                "📋 Detailed Description",
                placeholder="Please provide as much detail as possible about your issue...",
                help="Include error messages, when the issue started, what troubleshooting you've tried, etc.",
                height=150
            )

            # Enhanced file attachment
            uploaded_file = st.file_uploader("📎 Attach File (optional)",
                                           type=['jpg', 'jpeg', 'png', 'pdf', 'txt', 'doc', 'docx'],
                                           help="Upload screenshots, error logs, or relevant documents")

            # Additional information
            with st.expander("🔧 Additional Information (Optional)"):
                device_info = st.text_input("Device/OS Information", placeholder="e.g., Windows 10, iPhone 12, etc.")
                error_codes = st.text_input("Error Codes/Messages", placeholder="Any specific error codes or messages")
                previous_contact = st.checkbox("I have contacted support about this issue before")

            submit_ticket = st.form_submit_button("🚀 Submit Ticket", type="primary", use_container_width=True)

            if submit_ticket:
                if not subject or not description:
                    st.error("Please fill in both subject and description fields")
                else:
                    # Process priority
                    priority_level = priority.split(" - ")[0]

                    ticket_data = {
                        "user_id": user["_id"],
                        "subject": subject,
                        "description": description,
                        "category": category,
                        "priority": priority_level,
                        "contact_method": contact_method,
                        "urgency": urgency,
                        "device_info": device_info,
                        "error_codes": error_codes,
                        "previous_contact": previous_contact,
                        "status": "Open",
                        "created_at": datetime.utcnow(),
                        "updated_at": datetime.utcnow()
                    }

                    if uploaded_file:
                        ticket_data["attachment"] = uploaded_file.name

                    result = db.tickets.insert_one(ticket_data)

                    st.success("🎉 Ticket submitted successfully!")
                    st.info(f"📋 Your ticket ID is: **{str(result.inserted_id)[:8]}**")
                    st.info("📧 We'll respond to your ticket within 24 hours. You'll receive updates via your preferred contact method.")

                    # Show estimated response time based on priority
                    response_times = {"High": "2-4 hours", "Medium": "4-12 hours", "Low": "12-24 hours"}
                    st.info(f"⏰ Expected response time: **{response_times[priority_level]}**")
                    st.balloons()

    with tab3:
        st.markdown("### 💬 Live Chat Support")
        st.info("🔄 Live chat feature coming soon! For immediate assistance, please raise a ticket or call our support line.")

        # Simulated chat interface
        st.markdown("#### 🤖 Quick Help Assistant")

        quick_help_options = [
            "🌐 Internet connection issues",
            "💰 Billing and payment questions",
            "📶 Slow internet speeds",
            "🔧 Equipment troubleshooting",
            "📋 Plan changes and upgrades"
        ]

        selected_help = st.selectbox("What do you need help with?", ["Select an option..."] + quick_help_options)

        if selected_help != "Select an option...":
            help_responses = {
                "🌐 Internet connection issues": "Try restarting your modem and router. Unplug for 30 seconds, then plug back in. If the issue persists, please raise a ticket.",
                "💰 Billing and payment questions": "You can view your billing history in your account dashboard. For specific billing questions, please contact our billing department.",
                "📶 Slow internet speeds": "Run a speed test at speedtest.net. If speeds are significantly lower than your plan, try connecting directly to your modem with an ethernet cable.",
                "🔧 Equipment troubleshooting": "Check all cable connections are secure. Look for any damaged cables. If your equipment has indicator lights, note their colors and patterns.",
                "📋 Plan changes and upgrades": "You can upgrade your plan instantly through the 'Manage Plans' section. Downgrades take effect at your next billing cycle."
            }

            st.markdown(f"""
            <div style="background: #e8f5e8; padding: 1rem; border-radius: 8px; margin: 1rem 0;">
                <strong>🤖 Quick Help:</strong><br>
                {help_responses[selected_help]}
            </div>
            """, unsafe_allow_html=True)

    # Enhanced FAQ Section
    st.markdown("---")
    st.markdown("## ❓ Enhanced FAQ")

    faq_categories = {
        "🌐 Connection Issues": [
            ("My internet is slow. What should I do?", "Try restarting your modem and router. If the issue persists, run a speed test and contact us with the results. Check for interference from other devices."),
            ("Internet keeps disconnecting", "This could be due to loose cables, overheating equipment, or network congestion. Check all connections and ensure your equipment is well-ventilated."),
            ("Can't connect to WiFi", "Check if WiFi is enabled on your device. Try forgetting and reconnecting to the network. If issues persist, restart your router.")
        ],
        "🔧 Equipment": [
            ("How do I change my WiFi password?", "You can change your WiFi password by accessing your router's admin panel (usually 192.168.1.1) or contact our support team for assistance."),
            ("Router lights meaning", "Green/Blue: Normal operation. Red: Connection issue. Orange/Yellow: Limited connectivity. Flashing: Attempting to connect."),
            ("Equipment replacement", "If your equipment is faulty, we'll replace it free of charge during the warranty period. Contact support to arrange replacement.")
        ],
        "💰 Billing": [
            ("How can I view my bill?", "Your monthly bills are sent via email. You can also request a copy through your account dashboard or contact customer service."),
            ("Payment methods", "We accept credit cards, debit cards, bank transfers, and automatic payments. Set up autopay to never miss a payment."),
            ("Billing cycle questions", "Your billing cycle starts on the day you first activated service. Bills are generated 3 days before your due date.")
        ],
        "📋 Plans & Services": [
            ("How do I upgrade my plan?", "Visit the 'Manage Subscription' section in your dashboard. Upgrades take effect immediately with prorated billing."),
            ("Data usage monitoring", "Check your usage in the 'Usage Analytics' section. We'll notify you if you're approaching any data limits."),
            ("Service area coverage", "Check our coverage map on the website or contact us with your address to verify service availability.")
        ]
    }

    for category, faqs in faq_categories.items():
        with st.expander(f"{category} ({len(faqs)} questions)"):
            for question, answer in faqs:
                st.markdown(f"**Q: {question}**")
                st.markdown(f"A: {answer}")
                st.markdown("---")
def show_user_analytics():
    if 'user' not in st.session_state or not st.session_state.user:
        navigate_to("home")
        return

    user = st.session_state.user
    render_user_sidebar(user)

    st.title("📊 Enhanced Usage Analytics")
    st.markdown('<div style="background: linear-gradient(135deg, rgba(244, 58, 9, 0.1) 0%, rgba(255,138,80,0.1) 100%); padding: 1.5rem; border-radius: 15px; margin-bottom: 2rem; border-left: 5px solid #f43a09;">Track your internet usage and performance metrics with advanced insights.</div>', unsafe_allow_html=True)

    # Generate simulated usage data
    current_plan = get_user_current_plan(user.get('_id'))
    if not current_plan:
        st.warning("No active plan found. Please subscribe to a plan to view analytics.")
        return

    # Enhanced Usage Overview
    st.markdown("## 📈 This Month's Overview")

    col1, col2, col3, col4 = st.columns(4)

    # Enhanced simulated metrics
    data_used = random.randint(200, 800)  # GB
    avg_speed = current_plan['speed'] * random.uniform(0.85, 0.98)  # Mbps
    uptime = random.uniform(99.5, 99.9)  # %
    devices_connected = random.randint(5, 15)

    with col1:
        st.markdown(f"""
        <div class="enhanced-stats-card fade-in" style="text-align: center; padding: 1.5rem;">
            <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">📊</div>
            <h2 style="margin: 0; color: #f43a09;">{data_used} GB</h2>
            <p style="margin: 0; color: #666;">Data Used</p>
            <small style="color: #888;">vs {data_used + random.randint(-50, 50)} GB last month</small>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="enhanced-stats-card fade-in" style="text-align: center; padding: 1.5rem;">
            <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">⚡</div>
            <h2 style="margin: 0; color: #f43a09;">{avg_speed:.1f} Mbps</h2>
            <p style="margin: 0; color: #666;">Avg Speed</p>
            <small style="color: #888;">{(avg_speed/current_plan['speed']*100):.1f}% of plan speed</small>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="enhanced-stats-card fade-in" style="text-align: center; padding: 1.5rem;">
            <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">🔄</div>
            <h2 style="margin: 0; color: #f43a09;">{uptime:.1f}%</h2>
            <p style="margin: 0; color: #666;">Uptime</p>
            <small style="color: #888;">{'Excellent' if uptime > 99.8 else 'Good' if uptime > 99.5 else 'Fair'}</small>
        </div>
        """, unsafe_allow_html=True)

    with col4:
        st.markdown(f"""
        <div class="enhanced-stats-card fade-in" style="text-align: center; padding: 1.5rem;">
            <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">📱</div>
            <h2 style="margin: 0; color: #f43a09;">{devices_connected}</h2>
            <p style="margin: 0; color: #666;">Devices</p>
            <small style="color: #888;">Peak: {devices_connected + random.randint(1, 5)} devices</small>
        </div>
        """, unsafe_allow_html=True)

    # Enhanced Charts with tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Usage Trends", "⚡ Performance", "📱 Devices", "🎯 Insights"])

    with tab1:
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### 📈 Daily Usage Trend")

            # Generate 30 days of usage data
            days = list(range(1, 31))
            daily_usage = [random.randint(15, 40) for _ in days]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=days,
                y=daily_usage,
                mode='lines+markers',
                name='Daily Usage (GB)',
                line=dict(color='#f43a09', width=3),
                fill='tonexty',
                fillcolor='rgba(244, 58, 9, 0.1)'
            ))

            # Add average line
            avg_usage = sum(daily_usage) / len(daily_usage)
            fig.add_hline(y=avg_usage, line_dash="dash", line_color="white",
                         annotation_text=f"Average: {avg_usage:.1f} GB")

            fig.update_layout(
                title='Daily Data Usage (GB)',
                xaxis_title='Day of Month',
                yaxis_title='Usage (GB)',
                height=400,
                showlegend=False,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)'
            )

            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.markdown("### 📅 Weekly Usage Pattern")

            # Weekly usage pattern
            days_of_week = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
            weekly_usage = [random.randint(80, 150) for _ in days_of_week]

            fig = go.Figure(data=[
                go.Bar(
                    x=days_of_week,
                    y=weekly_usage,
                    marker_color='#f43a09',
                    text=weekly_usage,
                    textposition='auto',
                )
            ])

            fig.update_layout(
                title='Weekly Usage Pattern',
                xaxis_title='Day of Week',
                yaxis_title='Usage (GB)',
                height=400,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)'
            )

            st.plotly_chart(fig, use_container_width=True)

    with tab2:
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### ⚡ Speed Performance")

            # Generate hourly speed data for today
            hours = list(range(24))
            speeds = [current_plan['speed'] * random.uniform(0.8, 0.98) for _ in hours]

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=hours,
                y=speeds,
                mode='lines+markers',
                name='Speed (Mbps)',
                line=dict(color='#f43a09', width=2),
                marker=dict(size=6)
            ))

            # Add promised speed line
            fig.add_hline(
                y=current_plan['speed'],
                line_dash="dash",
                line_color="red",
                annotation_text=f"Plan Speed: {current_plan['speed']} Mbps"
            )

            fig.update_layout(
                title='Today\'s Speed Performance',
                xaxis_title='Hour of Day',
                yaxis_title='Speed (Mbps)',
                height=400,
                showlegend=False,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)'
            )

            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.markdown("### 📶 Signal Quality")

            # Signal quality metrics
            quality_metrics = ['Download', 'Upload', 'Ping', 'Jitter']
            quality_scores = [95, 92, 88, 90]  # Percentage scores

            fig = go.Figure()

            fig.add_trace(go.Scatterpolar(
                r=quality_scores,
                theta=quality_metrics,
                fill='toself',
                name='Signal Quality',
                line_color='#f43a09',
                fillcolor='rgba(244, 58, 9, 0.3)'
            ))

            fig.update_layout(
                polar=dict(
                    radialaxis=dict(
                        visible=True,
                        range=[0, 100]
                    )),
                showlegend=False,
                title="Network Quality Score",
                height=400
            )

            st.plotly_chart(fig, use_container_width=True)

    with tab3:
        st.markdown("### 📱 Connected Devices Analysis")

        # Enhanced device data
        device_data = [
            {"Device": "iPhone 13", "Type": "Mobile", "Data Used": f"{random.randint(50, 200)} GB", "Status": "Connected", "Signal": "Excellent"},
            {"Device": "MacBook Pro", "Type": "Laptop", "Data Used": f"{random.randint(100, 300)} GB", "Status": "Connected", "Signal": "Good"},
            {"Device": "Smart TV", "Type": "Entertainment", "Data Used": f"{random.randint(200, 500)} GB", "Status": "Connected", "Signal": "Excellent"},
            {"Device": "iPad Air", "Type": "Tablet", "Data Used": f"{random.randint(30, 100)} GB", "Status": "Offline", "Signal": "-"},
            {"Device": "PlayStation 5", "Type": "Gaming", "Data Used": f"{random.randint(150, 400)} GB", "Status": "Connected", "Signal": "Good"},
            {"Device": "Smart Speaker", "Type": "IoT", "Data Used": f"{random.randint(5, 20)} GB", "Status": "Connected", "Signal": "Fair"},
        ]

        df = pd.DataFrame(device_data)

        col1, col2 = st.columns([2,1])

        with col1:
            st.dataframe(df, use_container_width=True)

        with col2:
            # Device type distribution
            device_types = df['Type'].value_counts()

            fig = go.Figure(data=[go.Pie(
                labels=device_types.index,
                values=device_types.values,
                hole=0.4,
                marker_colors=['#f43a09', '#ff8a50', '#667eea', '#764ba2', '#f093fb', '#f5576c']
            )])

            fig.update_layout(
                title='Device Types',
                height=300
            )

            st.plotly_chart(fig, use_container_width=True)

        # Device usage over time
        st.markdown("#### 📊 Device Usage Timeline")

        # Simulated hourly usage by device type
        hours = list(range(24))
        mobile_usage = [random.randint(1, 5) for _ in hours]
        laptop_usage = [random.randint(2, 8) for _ in hours]
        entertainment_usage = [random.randint(5, 15) for _ in hours]

        fig = go.Figure()

        fig.add_trace(go.Scatter(x=hours, y=mobile_usage, name='Mobile', stackgroup='one', fillcolor='rgba(244, 58, 9, 0.7)'))
        fig.add_trace(go.Scatter(x=hours, y=laptop_usage, name='Laptop', stackgroup='one', fillcolor='rgba(255, 138, 80, 0.7)'))
        fig.add_trace(go.Scatter(x=hours, y=entertainment_usage, name='Entertainment', stackgroup='one', fillcolor='rgba(102, 126, 234, 0.7)'))

        fig.update_layout(
            title='Hourly Usage by Device Type',
            xaxis_title='Hour of Day',
            yaxis_title='Data Usage (GB)',
            height=400
        )

        st.plotly_chart(fig, use_container_width=True)

    with tab4:
        st.markdown("### 🎯 AI-Powered Insights & Recommendations")

        # Generate insights based on usage patterns
        insights = []

        if avg_speed < current_plan['speed'] * 0.9:
            insights.append({
                "type": "warning",
                "icon": "⚠️",
                "title": "Speed Performance Alert",
                "description": f"Your average speed ({avg_speed:.1f} Mbps) is below expected ({current_plan['speed']} Mbps). Consider checking your equipment or contacting support.",
                "action": "Run speed test and check equipment placement"
            })

        if data_used > 600:
            insights.append({
                "type": "info",
                "icon": "📈",
                "title": "High Data Usage",
                "description": f"You've used {data_used} GB this month, which is quite high. Consider upgrading to a plan with more data allowance.",
                "action": "View upgrade options in Manage Plans"
            })

        if devices_connected > 10:
            insights.append({
                "type": "tip",
                "icon": "📱",
                "title": "Many Connected Devices",
                "description": f"You have {devices_connected} devices connected. This might impact your internet speed during peak usage times.",
                "action": "Consider upgrading to a higher speed plan"
            })

        if uptime > 99.8:
            insights.append({
                "type": "success",
                "icon": "✅",
                "title": "Excellent Reliability",
                "description": f"Your connection uptime is {uptime:.1f}%, which is excellent! Keep up the good network maintenance.",
                "action": "No action needed - you're doing great!"
            })

        # Usage pattern insights
        peak_hour = hours[speeds.index(max(speeds))]
        insights.append({
            "type": "info",
            "icon": "🕐",
            "title": "Peak Usage Time",
            "description": f"Your peak internet usage typically occurs around {peak_hour}:00. Plan heavy downloads during off-peak hours for better performance.",
            "action": "Schedule large downloads during low-usage periods"
        })

        if not insights:
            insights.append({
                "type": "success",
                "icon": "🎉",
                "title": "All Systems Normal",
                "description": "Your internet usage patterns look healthy. No issues detected this month.",
                "action": "Keep up the good usage habits!"
            })

        for insight in insights:
            color_map = {
                "warning": "#ffc107",
                "info": "#17a2b8",
                "tip": "#f43a09",
                "success": "#28a745"
            }

            st.markdown(f"""
            <div class="enhanced-card" style="border-left: 4px solid {color_map[insight['type']]};">
                <div style="display: flex; align-items: center; gap: 1rem;">
                    <div style="font-size: 2.5rem;">{insight['icon']}</div>
                    <div style="flex: 1;">
                        <h4 style="margin: 0; color: {color_map[insight['type']]};">{insight['title']}</h4>
                        <p style="margin: 0.5rem 0 0 0; color: white;">{insight['description']}</p>
                        <small style="color: #888; font-style: italic;">💡 Recommended action: {insight['action']}</small>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        # Usage predictions
        st.markdown("#### 🔮 Usage Predictions")

        # Predict next month's usage
        predicted_usage = data_used * random.uniform(0.9, 1.1)
        predicted_cost = current_plan['price']

        col1, col2 = st.columns(2)

        with col1:
            st.markdown(f"""
            <div class="enhanced-card" style="text-align: center;">
                <h4 style="color: #f43a09;">📊 Next Month Prediction</h4>
                <div style="font-size: 2rem; font-weight: bold; color: #333; margin: 1rem 0;">{predicted_usage:.0f} GB</div>
                <p style="color: white;">Estimated data usage</p>
                <small style="color: #888;">Based on current usage patterns</small>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown(f"""
            <div class="enhanced-card" style="text-align: center;">
                <h4 style="color: #f43a09;">💰 Cost Optimization</h4>
                <div style="font-size: 2rem; font-weight: bold; color: #333; margin: 1rem 0;">₹{predicted_cost:.2f}</div>
                <p style="color: white;">Current monthly cost</p>
                <small style="color: #888;">{'Consider upgrading for better value' if data_used > 500 else 'Your plan fits your usage well'}</small>
            </div>
            """, unsafe_allow_html=True)