import streamlit as st
from datetime import datetime
from auth import (
    init_database, sync_url_with_session, get_current_page, navigate_to,
    show_home_page, show_signin_page, show_signup_page, 
    show_forgot_password_page, show_reset_password_page
)
from admin_dashboard import (
    show_admin_dashboard, show_user_management, show_plan_management,
    show_ticket_management, show_analytics, show_system_config
)
from customer_dashboard import (
    show_user_dashboard, show_browse_plans, show_manage_plans,
    show_my_tickets, show_user_analytics, show_payments_bills, show_chat_ai
)

# Enhanced CSS Styling with improved colors and features
def inject_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    .main .block-container {
        padding-top: 0rem;
        padding-bottom: 0rem;
        max-width: 100%;
    }
    
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .stDeployButton {visibility: hidden;}
    
    /* Hero Section: black background, white text */
    .hero-container {
        background: black;
        color: #fff;
        padding: 3rem 2rem;
        border-radius: 20px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        margin: 2rem 0;
        text-align: center;
        transition: all 0.3s ease;
        border: 2px solid transparent;
    }
    
    .hero-container:hover {
        border-color: #ff6b35;
        box-shadow: 0 15px 40px rgba(255, 107, 53, 0.2);
        transform: translateY(-5px);
    }
    
    .hero-title {
        font-size: 4rem;
        font-weight: 700;
        margin-bottom: 1rem;
        background: linear-gradient(135deg, #ff6b35 0%, #ff8a50 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-shadow: none;
    }
    
    .hero-subtitle {
        font-size: 1.5rem;
        margin-bottom: 2rem;
        color: #ccc;
    }
    
    /* Enhanced feature cards: white background, black text */
    .feature-card {
        background: #fff;
        color: #000;
        transition: all 0.3s ease;
        border: 2px solid transparent;
    }
    
    .feature-card:hover {
        border-color: #ff6b35;
        transform: translateY(-8px);
        box-shadow: 0 20px 40px rgba(255, 107, 53, 0.2);
    }
    
    /* City plan cards: white background, black text */
    .city-plan-card {
        background: linear-gradient(145deg, #ffffff 0%, #f8f9fa 100%);
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 10px 25px rgba(0,0,0,0.1);
        border: 2px solid transparent;
        transition: all 0.3s ease;
        color: #000;
    }
    
    .city-plan-card:hover {
        border-color: #ff6b35;
        transform: translateY(-5px);
        box-shadow: 0 15px 35px rgba(255, 107, 53, 0.2);
    }
    
    /* Auth Container: white background, black text */
    .auth-container {
        max-width: 450px;
        margin: 2rem auto;
        background: rgba(255, 255, 255, 0.98);
        backdrop-filter: blur(20px);
        border-radius: 20px;
        padding: 3rem;
        box-shadow: 0 25px 50px rgba(0,0,0,0.15);
        border: 2px solid transparent;
        transition: all 0.3s ease;
        color: #000;
    }
    
    .auth-container:hover {
        border-color: rgba(255, 107, 53, 0.3);
    }
    
    .auth-title {
        text-align: center;
        font-size: 2.5rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
        background: linear-gradient(135deg, #ff6b35 0%, #ff8a50 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .auth-subtitle {
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
        font-size: 1.1rem;
    }
    
    /* Enhanced Form Elements: white background, black text */
    .stTextInput > div > div > input {
        border: 2px solid #e1e5e9;
        border-radius: 12px;
        padding: 0.8rem 1rem;
        font-size: 1rem;
        background: #fafbfc;
        transition: all 0.3s ease;
        color: #000;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #ff6b35;
        box-shadow: 0 0 0 3px rgba(255, 107, 53, 0.1);
        background: white;
        color: #000;
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #ff6b35 0%, #ff8a50 100%);
        color: white;
        border: none;
        border-radius: 12px;
        padding: 0.8rem 1.5rem;
        font-size: 1rem;
        font-weight: 600;
        width: 100%;
        transition: all 0.3s ease;
        margin-top: 0.5rem;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(255, 107, 53, 0.3);
        background: linear-gradient(135deg, #e55a2b 0%, #ff7043 100%);
    }
    
    /* Enhanced Alerts: white/very light backgrounds, black text */
    .success-alert {
        background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%);
        color: #155724;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #28a745;
        margin: 1rem 0;
        font-weight: 500;
    }
    
    .error-alert {
        background: linear-gradient(135deg, #f8d7da 0%, #f5c6cb 100%);
        color: #721c24;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #dc3545;
        margin: 1rem 0;
        font-weight: 500;
    }
    
    .info-alert {
        background: linear-gradient(135deg, #d1ecf1 0%, #bee5eb 100%);
        color: #0c5460;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #17a2b8;
        margin: 1rem 0;
        font-weight: 500;
    }
    
    /* Enhanced Sidebar: colored background, white text */
    .enhanced-sidebar {
        background: linear-gradient(135deg, #ff6b35 0%, #ff8a50 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 15px;
        margin-bottom: 1rem;
        box-shadow: 0 10px 30px rgba(255, 107, 53, 0.3);
    }
    
    .sidebar-header {
        display: flex;
        flex-direction: column;
        align-items: center;
        margin-bottom: 2rem;
        text-align: center;
        padding: 1.5rem;
        background: rgba(255, 255, 255, 0.1);
        border-radius: 10px;
        backdrop-filter: blur(10px);
        color: #fff;
    }
    
    .sidebar-avatar {
        width: 60px;
        height: 60px;
        border-radius: 50%;
        background: linear-gradient(135deg, #fff 0%, #f8f9fa 100%);
        color: #ff6b35;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 24px;
        font-weight: bold;
        margin-bottom: 0.5rem;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }
    
    .sidebar-name {
        font-size: 1.2rem;
        font-weight: 600;
        margin: 0;
        color: #fff;
    }
    
    .sidebar-role {
        font-size: 0.9rem;
        opacity: 0.8;
        margin: 0;
        color: #fff;
    }
    
    /* Enhanced Cards: white background, black text */
    .enhanced-card {
        background: white;
        border-radius: 20px;
        padding: 2rem;
        box-shadow: 0 15px 35px rgba(0,0,0,0.1);
        margin-bottom: 2rem;
        border: 1px solid rgba(0,0,0,0.05);
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
        color: #000;
    }
    
    .enhanced-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(135deg, #ff6b35 0%, #ff8a50 100%);
    }
    
    .enhanced-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 20px 40px rgba(0,0,0,0.15);
    }
    
    /* Enhanced Stats Cards: white background, black text */
    .enhanced-stats-card {
        background: white;
        border-radius: 15px;
        padding: 1.5rem;
        box-shadow: 0 10px 25px rgba(0,0,0,0.1);
        text-align: center;
        transition: all 0.3s ease;
        border-left: 4px solid;
        border: 2px solid transparent;
        color: #000;
    }
    
    .enhanced-stats-card.users { border-left-color: #ff6b35; }
    .enhanced-stats-card.plans { border-left-color: #ff8a50; }
    .enhanced-stats-card.tickets { border-left-color: #667eea; }
    .enhanced-stats-card.revenue { border-left-color: #28a745; }
    
    .enhanced-stats-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 15px 30px rgba(0,0,0,0.15);
        border-color: #ff6b35;
    }
    
    .stats-icon {
        font-size: 2.5rem;
        margin-bottom: 0.5rem;
        opacity: 0.8;
    }
    
    .stats-number {
        font-size: 2rem;
        font-weight: 700;
        color: #333;
        margin: 0;
    }
    
    .stats-label {
        font-size: 0.9rem;
        color: #666;
        margin: 0;
    }
    
    /* Enhanced status badges: light backgrounds, dark text */
    .status-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        margin-left: 0.5rem;
    }
    
    .status-active { background: #d4edda; color: #155724; }
    .status-inactive { background: #f8d7da; color: #721c24; }
    .status-open { background: #f8d7da; color: #721c24; }
    .status-in-progress { background: #fff3cd; color: #856404; }
    .status-closed { background: #d4edda; color: #155724; }
    
    .priority-high { background: #f8d7da; color: #721c24; }
    .priority-medium { background: #fff3cd; color: #856404; }
    .priority-low { background: #d1ecf1; color: #0c5460; }
    
    /* Enhanced Animations */
    .fade-in {
        animation: fadeIn 0.5s ease-in-out;
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    /* Enhanced Plan Card Styles: white background, black text */
    .enhanced-plan-card {
        background: white;
        border-radius: 15px;
        padding: 1.5rem;
        box-shadow: 0 10px 25px rgba(0,0,0,0.1);
        margin-bottom: 1.5rem;
        border: 2px solid rgba(255, 107, 53, 0.1);
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
        color: #000;
    }
    
    .enhanced-plan-card.active-plan {
        border: 2px solid #28a745;
    }
    
    .enhanced-plan-card.inactive-plan {
        opacity: 0.7;
        border: 2px solid #dc3545;
    }
    
    .enhanced-plan-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(135deg, #ff6b35 0%, #ff8a50 100%);
    }
    
    .enhanced-plan-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 30px rgba(255, 107, 53, 0.2);
        border-color: #ff6b35;
    }
    
    .plan-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 1rem;
    }
    
    .plan-name {
        font-size: 1.5rem;
        font-weight: 600;
        color: #ff6b35;
        margin: 0;
    }
    
    .plan-price {
        font-size: 1.5rem;
        font-weight: 700;
        color: #ff6b35;
        margin: 0;
    }
    
    /* Fixed Sidebar Styles */
    [data-testid="stSidebar"] {
        min-width: 300px !important;
        max-width: 300px !important;
    }
    
    button[title="View sidebar"] {
        display: none !important;
    }
    
    .css-1lcbmhc.e1fqkh3o4 {
        display: none !important;
    }
    
    /* Enhanced table styling: white background, black text */
    .enhanced-table table {
        width: 100%;
        border-collapse: collapse;
        margin: 1rem 0;
        background: white;
        border-radius: 10px;
        overflow: hidden;
        box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        color: #000;
    }
    
    .enhanced-table th {
        background: linear-gradient(135deg, #ff6b35 0%, #ff8a50 100%);
        color: white;
        padding: 1rem;
        text-align: left;
        font-weight: 600;
    }
    
    .enhanced-table td {
        padding: 1rem;
        border-bottom: 1px solid #f0f0f0;
        color: #000;
    }
    
    .enhanced-table tr:hover {
        background: #f8f9fa;
        color: #000;
    }
    
    /* Enhanced Plan Cards with Categories: white background, black text */
    .enhanced-plan-card {
        background: white;
        border-radius: 20px;
        padding: 2rem;
        box-shadow: 0 15px 35px rgba(0,0,0,0.1);
        margin-bottom: 2rem;
        border: 2px solid rgba(255, 107, 53, 0.1);
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
        color: #000;
    }
    
    .enhanced-plan-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 4px;
        background: linear-gradient(135deg, #ff6b35 0%, #ff8a50 100%);
    }
    
    .enhanced-plan-card:hover {
        transform: translateY(-8px);
        box-shadow: 0 25px 50px rgba(0,0,0,0.15);
        border-color: #ff6b35;
    }
    
    /* Category-specific styling */
    .entertainment-card {
        border-left: 5px solid #e91e63;
    }
    
    .entertainment-card::before {
        background: linear-gradient(135deg, #e91e63 0%, #f06292 100%);
    }
    
    .data-unlimited-card {
        border-left: 5px solid #2196f3;
    }
    
    .data-unlimited-card::before {
        background: linear-gradient(135deg, #2196f3 0%, #64b5f6 100%);
    }
    
    .talktime-card {
        border-left: 5px solid #4caf50;
    }
    
    .talktime-card::before {
        background: linear-gradient(135deg, #4caf50 0%, #81c784 100%);
    }
    
    .truly-5g-card {
        border-left: 5px solid #9c27b0;
    }
    
    .truly-5g-card::before {
        background: linear-gradient(135deg, #9c27b0 0%, #ba68c8 100%);
    }
    
    .business-card {
        border-left: 5px solid #ff9800;
    }
    
    .business-card::before {
        background: linear-gradient(135deg, #ff9800 0%, #ffb74d 100%);
    }
    
    .featured-card {
        border: 3px solid #ff6b35;
        box-shadow: 0 20px 40px rgba(255, 107, 53, 0.3);
    }
    
    .category-badge {
        position: absolute;
        top: 15px;
        right: 15px;
        background: rgba(255, 107, 53, 0.1);
        color: #ff6b35;
        padding: 5px 12px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    
    .featured-badge {
        position: absolute;
        top: 15px;
        left: 15px;
        background: linear-gradient(135deg, #ff6b35 0%, #ff8a50 100%);
        color: white;
        padding: 5px 12px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    
    .plan-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 1rem;
        margin-top: 1rem;
    }
    
    .plan-name {
        font-size: 1.5rem;
        font-weight: 700;
        color: #333;
        margin: 0;
    }
    
    .plan-price {
        font-size: 2rem;
        font-weight: 700;
        color: #ff6b35;
        margin: 0;
    }
    
    .plan-speed {
        font-size: 1.2rem;
        font-weight: 600;
        color: #666;
        margin-bottom: 0.5rem;
    }
    
    .plan-data {
        font-size: 1rem;
        color: #888;
        margin-bottom: 1rem;
    }
    
    .plan-description {
        color: #333;
        font-size: 0.9rem;
        margin: 1rem 0;
        line-height: 1.5;
    }
    
    .plan-features {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin-top: 1rem;
    }
    
    .feature-tag {
        background: #f0f0f0;
        color: #666;
        padding: 4px 8px;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: 500;
    }
    
    /* Simple card styling for plan cards */
    .stContainer > div {
        background: white;
        border-radius: 10px;
        padding: 20px;
        margin: 10px 0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        border: 1px solid #e0e0e0;
    }
    
    /* Add some spacing between sections */
    .stMarkdown {
        margin-bottom: 10px;
    }
    </style>
    """, unsafe_allow_html=True)

# Enhanced AI Chatbot Functions
def get_chatbot_response(message):
    responses = {
        "hello": "Hello! Welcome to BroadConnect! 🌐 How can I assist you today?",
        "hi": "Hi there! 👋 I'm here to help with any questions about our broadband services.",
        "plans": "We offer 4 main plans: Starter Connect (50 Mbps, ₹29.99), Family Stream (200 Mbps, ₹59.99), Power User Pro (500 Mbps, ₹89.99), and Business Elite (1000 Mbps, ₹129.99). Which one interests you?",
        "pricing": "Our plans start from ₹29.99/month for Starter Connect up to ₹129.99/month for Business Elite. All plans include reliable connection and 24/7 support.",
        "speed": "We offer speeds from 50 Mbps up to 1 Gbps depending on your plan. What speed do you need for your usage?",
        "support": "Our support team is available 24/7! 🎫 You can raise a ticket through your dashboard or contact us directly at support@broadconnect.com",
        "installation": "Installation is typically completed within 2-3 business days. Our technicians will coordinate with you for the best time. Installation is FREE! 🆓",
        "billing": "Billing is monthly in advance. You can view and manage your billing through your dashboard. We accept all major payment methods.",
        "upgrade": "You can upgrade your plan anytime through your dashboard! ⬆️ The change takes effect immediately with prorated billing.",
        "downgrade": "Downgrades are processed at the end of your current billing cycle to ensure you get full value from your current plan.",
        "data": "Most of our plans come with generous data allowances. Our higher-tier plans include unlimited data! 📊",
        "coverage": "We provide coverage in most metropolitan areas including Vijayawada, Hyderabad, Chennai, Mumbai, and more! Check our coverage map.",
        "contract": "We offer flexible no-contract options! 📝 You're free to change or cancel anytime without penalties.",
        "equipment": "We provide modern router/modem combo with all plans. Professional installation includes setup and configuration. 🔧",
        "outage": "If you're experiencing an outage, please check our status page or raise a support ticket. We'll resolve it ASAP! ⚡",
        "cancel": "You can cancel your service anytime through customer support. We're sorry to see you go! 😢",
        "payment": "We accept all major credit cards, bank transfers, and automatic payments for your convenience. 💳",
        "thank": "You're welcome! 😊 Is there anything else I can help you with today?",
        "bye": "Thank you for choosing BroadConnect! Have a great day! 🌟",
        "city": "We serve major cities including Vijayawada, Hyderabad, Chennai, Mumbai, Rajahmundry, Vizag, Bangalore, Delhi, Pune, and Kolkata! 🏙️",
        "wifi": "All our plans include high-performance WiFi routers with excellent coverage. Need help with WiFi setup? Contact our support team! 📶"
    }
    
    message_lower = message.lower()
    
    for key in responses:
        if key in message_lower:
            return responses[key]
    
    return "I'm sorry, I didn't understand that. 🤔 Could you please rephrase your question? I can help with plans, pricing, installation, billing, technical support, and coverage areas!"

# Enhanced Chatbot Rendering
def render_chatbot():
    # Initialize chat messages in session state
    if 'chat_messages' not in st.session_state:
        st.session_state.chat_messages = []
    
    # Initialize chat visibility
    if 'chat_visible' not in st.session_state:
        st.session_state.chat_visible = False
    
    # Chatbot container
    if st.session_state.chat_visible:
        with st.expander("💬 Chat with BroadConnect AI Assistant", expanded=True):
            # Welcome message
            if not st.session_state.chat_messages:
                st.markdown("""
                <div style='background: linear-gradient(135deg, #ff6b35 0%, #ff8a50 100%); color: white; padding: 1rem; border-radius: 10px; margin-bottom: 1rem;'>
                    <strong>🤖 BroadConnect AI Assistant</strong><br>
                    Hi! I'm here to help you with any questions about our services, plans, or technical support. Just type your question below!
                </div>
                """, unsafe_allow_html=True)
            
            # Display chat messages
            for msg in st.session_state.chat_messages:
                if msg['role'] == 'user':
                    st.markdown(f"""
                    <div style='text-align: right; margin: 10px 0;'>
                        <span style='background: linear-gradient(135deg, #ff6b35 0%, #ff8a50 100%); color: white; padding: 8px 12px; border-radius: 18px; display: inline-block; max-width: 70%;'>
                            {msg['content']}
                        </span>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div style='text-align: left; margin: 10px 0;'>
                        <span style='background-color: #f0f0f0; color: #000; padding: 8px 12px; border-radius: 18px; display: inline-block; max-width: 70%;'>
                            🤖 {msg['content']}
                        </span>
                    </div>
                    """, unsafe_allow_html=True)
            
            # Quick action buttons
            st.markdown("**Quick Questions:**")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("📋 View Plans", key="quick_plans"):
                    st.session_state.chat_messages.append({"role": "user", "content": "Tell me about your plans"})
                    response = get_chatbot_response("plans")
                    st.session_state.chat_messages.append({"role": "bot", "content": response})
                    st.rerun()
            
            with col2:
                if st.button("💰 Pricing Info", key="quick_pricing"):
                    st.session_state.chat_messages.append({"role": "user", "content": "What are your prices?"})
                    response = get_chatbot_response("pricing")
                    st.session_state.chat_messages.append({"role": "bot", "content": response})
                    st.rerun()
            
            with col3:
                if st.button("🎫 Get Support", key="quick_support"):
                    st.session_state.chat_messages.append({"role": "user", "content": "I need support"})
                    response = get_chatbot_response("support")
                    st.session_state.chat_messages.append({"role": "bot", "content": response})
                    st.rerun()
            
            # Input form
            with st.form("chat_form", clear_on_submit=True):
                user_input = st.text_input("💬 Type your message here...", key="chat_input", placeholder="Ask me anything about BroadConnect services...")
                
                col1, col2 = st.columns([3,1])
                with col1:
                    submit_button = st.form_submit_button("Send 📤", use_container_width=True)
                with col2:
                    clear_button = st.form_submit_button("Clear 🗑️", use_container_width=True)
                
                if submit_button and user_input:
                    # Add user message to chat
                    st.session_state.chat_messages.append({"role": "user", "content": user_input})
                    
                    # Get bot response
                    bot_response = get_chatbot_response(user_input)
                    st.session_state.chat_messages.append({"role": "bot", "content": bot_response})
                    
                    # Rerun to update the chat
                    st.rerun()
                
                if clear_button:
                    st.session_state.chat_messages = []
                    st.rerun()
    else:
        # Enhanced chat toggle button
        if st.button("💬", key="chat_toggle", help="Get instant help with our AI-powered assistant"):
            st.session_state.chat_visible = True
            st.rerun()

# Simple Floating Chat Button - Uses existing chatbot functionality


# Main Application
def main():
    st.set_page_config(
        page_title="BroadConnect - Premium Broadband Services",
        page_icon="🌐",
        layout="wide",
        initial_sidebar_state="expanded"  # Ensure sidebar is expanded by default
    )
    
    # Initialize database
    init_database()
    
    # Inject enhanced CSS
    inject_css()
    
    # Initialize session state
    if 'page' not in st.session_state:
        st.session_state.page = 'home'
    if 'user' not in st.session_state:
        st.session_state.user = None
    if 'user_page' not in st.session_state:
        st.session_state.user_page = 1
    
    # Sync URL parameters with session state
    sync_url_with_session()
    
    # Get current page
    current_page = get_current_page()
    
    # Check authentication for protected pages
    protected_pages = ['dashboard', 'user_management', 'plan_management', 'ticket_management', 
                      'analytics', 'system_config', 'browse_plans', 'manage_plans', 'my_tickets', 'user_analytics', 'payments_bills', 'chat_ai']
    
    if current_page in protected_pages and not st.session_state.user:
        st.error("🔒 Please sign in to access this page")
        navigate_to("signin")
        return
    
    # Page routing
    try:
        if current_page == 'home':
            show_home_page()
            render_chatbot()
        elif current_page == 'signin':
            show_signin_page()
        elif current_page == 'signup':
            show_signup_page()
        elif current_page == 'forgot_password':
            show_forgot_password_page()
        elif current_page == 'reset_password':
            show_reset_password_page()
        elif current_page == 'dashboard':
            if st.session_state.user['role'] == 'admin':
                show_admin_dashboard()
            else:
                show_user_dashboard()
            render_chatbot()
        elif current_page == 'user_management' and st.session_state.user['role'] == 'admin':
            show_user_management()
            render_chatbot()
        elif current_page == 'plan_management' and st.session_state.user['role'] == 'admin':
            show_plan_management()
            render_chatbot()
        elif current_page == 'ticket_management' and st.session_state.user['role'] == 'admin':
            show_ticket_management()
            render_chatbot()
        elif current_page == 'analytics' and st.session_state.user['role'] == 'admin':
            show_analytics()
            render_chatbot()
        elif current_page == 'system_config' and st.session_state.user['role'] == 'admin':
            show_system_config()
            render_chatbot()
        elif current_page == 'browse_plans' and st.session_state.user['role'] == 'user':
            show_browse_plans()
            render_chatbot()
        elif current_page == 'manage_plans' and st.session_state.user['role'] == 'user':
            show_manage_plans()
            render_chatbot()
        elif current_page == 'my_tickets' and st.session_state.user['role'] == 'user':
            show_my_tickets()
            render_chatbot()
        elif current_page == 'user_analytics' and st.session_state.user['role'] == 'user':
            show_user_analytics()
            render_chatbot()
        elif current_page == 'payments_bills' and st.session_state.user['role'] == 'user':
            show_payments_bills()
            render_chatbot()
        elif current_page == 'chat_ai' and st.session_state.user['role'] == 'user':
            show_chat_ai()
            render_chatbot()
        else:
            st.error("❌ Page not found or access denied")
            if st.button("🏠 Go Home"):
                navigate_to("home")
    
    except Exception as e:
        st.error(f"⚠️ An error occurred: {str(e)}")
        st.error("Please try refreshing the page or contact support if the problem persists.")
        if st.button("🏠 Go Home"):
            navigate_to("home")
    

if __name__ == "__main__":
    main()