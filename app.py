import streamlit as st
import pandas as pd
from datetime import datetime
import base64
from io import BytesIO
from PIL import Image
import random
import time

# --- 1. CONFIGURATION AND INITIAL STATE (MOCK DB) ---

# Set a unique key for the application ID (helpful for hypothetical deployment)
APP_ID = "SkinovaAi_App_V1"

def init_session_state():
    """Initializes the mock database and application state."""
    if 'initialized' not in st.session_state:
        st.session_state.initialized = True
        
        # UI State
        st.session_state.page = 'login'
        st.session_state.logged_in = False
        st.session_state.current_user_email = None
        st.session_state.dark_mode = False

        # Mock Database Tables
        st.session_state.users = pd.DataFrame(
            columns=['email', 'password', 'name', 'plan', 'referral_code', 'referred_by', 'referral_points', 'academy_progress']
        )
        # Seed an admin user for easy testing (password is 'password')
        st.session_state.users.loc[0] = ['admin@skinova.ai', 'password', 'Admin User', 'Premium', 'SKIN_A_100', None, 500, {'Cleansing': True, 'Anti-aging': False, 'Acne-care': True, 'Diet': False, 'Mental Health': False}]

        st.session_state.analysis_history = pd.DataFrame(
            columns=['user_email', 'date', 'image_b64', 'skin_type', 'acne_level', 'wrinkle_level']
        )
        
        st.session_state.forum_posts = pd.DataFrame(
            data={
                'id': [1, 2],
                'user_email': ['admin@skinova.ai', 'user@example.com'],
                'category': ['Anti-aging', 'Acne-care'],
                'title': ['Best Vitamin C Serum?', 'Why does my T-Zone get so oily?'],
                'content': ['Looking for recommendations for a powerful, non-irritating Vitamin C serum for sensitive skin.', 'I have combination skin, but my T-Zone is always shiny by midday. Any product or routine suggestions?'],
                'upvotes': [15, 8],
                'replies': [
                    [{'user': 'Jane Doe', 'text': 'Try the Skinceuticals CE Ferulic, worth the splurge!'},
                     {'user': 'Alex K.', 'text': 'The Ordinary Ascorbic Acid is a great budget option.'}],
                    [{'user': 'Dr. Expert', 'text': 'This is common! Look for niacinamide in your routine to help regulate oil production.'}]
                ]
            },
            columns=['id', 'user_email', 'category', 'title', 'content', 'upvotes', 'replies']
        )
        
        st.session_state.bookings = pd.DataFrame(
            columns=['user_email', 'date_time', 'type', 'expert_name']
        )

        st.session_state.quiz_scores = pd.DataFrame(
            columns=['user_email', 'quiz_category', 'score', 'date']
        )

# --- 2. DATA / MOCK CONTENT ---

PRODUCT_RECOMMENDATIONS = {
    'Oily': ['Oil Control Cleanser', 'Salicylic Acid Toner', 'Lightweight Gel Moisturizer'],
    'Dry': ['Cream Cleanser', 'Hyaluronic Acid Serum', 'Rich Barrier Cream'],
    'Normal': ['Gentle Foaming Cleanser', 'Hydrating Mist', 'SPF 30 Daily Lotion']
}

ACADEMY_CONTENT = {
    'Cleansing': {
        'type': 'video', 'link': 'https://www.youtube.com/embed/H009oYV9-T8', 
        'article': "## The Art of the Double Cleanse\nDouble cleansing is a method originating from Korea that involves using two types of cleansers: an oil-based cleanser followed by a water-based cleanser.\n\n### Step 1: Oil-Based Cleanser\nThis dissolves oil-based impurities like sebum, sunscreen, and makeup.\n\n### Step 2: Water-Based Cleanser\nThis removes water-based residue like sweat and dirt, ensuring your skin is perfectly prepped for treatment.",
        'quiz': {
            'q1': {'text': 'What is the primary purpose of the first step (oil-based) in a double cleanse?', 'options': ['Exfoliate dead skin', 'Remove water-based impurities', 'Dissolve sunscreen and makeup', 'Hydrate the skin'], 'answer': 'Dissolve sunscreen and makeup'},
        }
    },
    'Anti-aging': {
        'type': 'article', 'link': 'https://www.youtube.com/embed/j4F2o1rX_2o',
        'article': "## Retinol: The Gold Standard\nRetinol (Vitamin A derivative) is proven to boost collagen production, increase cell turnover, and reduce the appearance of fine lines and wrinkles. Start slow (1-2 times a week) to build tolerance and always use SPF during the day.",
        'quiz': {
            'q1': {'text': 'Which ingredient is considered the gold standard for anti-aging?', 'options': ['Niacinamide', 'Vitamin E', 'Retinol', 'Ceramides'], 'answer': 'Retinol'},
        }
    },
    'Acne-care': {
        'type': 'video', 'link': 'https://www.youtube.com/embed/4yW4t9i1r1k', 
        'article': "## Benzoyl Peroxide vs. Salicylic Acid\n- **Benzoyl Peroxide:** Kills acne-causing bacteria and reduces inflammation.\n- **Salicylic Acid (BHA):** Exfoliates inside the pore lining, breaking down blackheads and whiteheads.",
        'quiz': {
            'q1': {'text': 'Which acid primarily targets the inside of the pore lining?', 'options': ['Glycolic Acid', 'Lactic Acid', 'Salicylic Acid', 'Azelaic Acid'], 'answer': 'Salicylic Acid'},
        }
    },
    'Diet': {
        'type': 'article', 'link': 'https://www.youtube.com/embed/c1f5b4QcI4M',
        'article': "## The Gut-Skin Axis\nInflammation in the gut often manifests on the skin. Consuming probiotics (fermented foods) and prebiotics (fiber) can significantly improve skin clarity and hydration.",
        'quiz': {
            'q1': {'text': 'What is the key relationship between the gut and skin health called?', 'options': ['The Microbiome Loop', 'The Gut-Skin Axis', 'The Digestive Feedback', 'The Immune Pathway'], 'answer': 'The Gut-Skin Axis'},
        }
    },
    'Mental Health': {
        'type': 'video', 'link': 'https://www.youtube.com/embed/O-6f5wQXUhk',
        'article': "## Stress Management for Better Skin\nCortisol (the stress hormone) can trigger oil production and inflammation, worsening acne and eczema. Simple meditation and deep breathing exercises can lower cortisol levels.",
        'quiz': {
            'q1': {'text': 'Which hormone, released during stress, can worsen skin conditions?', 'options': ['Estrogen', 'Insulin', 'Dopamine', 'Cortisol'], 'answer': 'Cortisol'},
        }
    }
}

REFERRAL_REWARDS = {
    1: 50,  # 1 referral = 50 points
    3: 150, # 3 referrals = 150 points
    5: 300  # 5 referrals = 300 points
}
POINT_TO_DISCOUNT = 100 # 100 points = $10 discount mock

# --- 3. HELPER FUNCTIONS ---

def get_current_user_data():
    """Retrieves the current user's data row from the DataFrame."""
    if st.session_state.current_user_email:
        return st.session_state.users[st.session_state.users['email'] == st.session_state.current_user_email].iloc[0]
    return None

def is_premium(user_data):
    """Checks if the user has the Premium plan."""
    return user_data is not None and user_data['plan'] == 'Premium'

def is_pro(user_data):
    """Checks if the user has the Pro plan (or Premium)."""
    return user_data is not None and user_data['plan'] in ['Pro', 'Premium']

def update_user_data(field, value):
    """Updates a single field for the current user in the mock DB."""
    if st.session_state.current_user_email:
        idx = st.session_state.users[st.session_state.users['email'] == st.session_state.current_user_email].index[0]
        st.session_state.users.loc[idx, field] = value

def set_page(page_name):
    """Router function."""
    st.session_state.page = page_name

# --- 4. UI/CSS STYLING ---

def set_app_styles():
    """Applies global and conditional CSS styles for UI aesthetics."""
    
    # Base Colors
    BLUE_SOFT = "#4A90E2"
    PASTEL_PINK = "#FDE2E8"
    PASTEL_BLUE = "#E2F0FD"
    PASTEL_GREEN = "#E2FDE8"
    
    # Dynamic Colors based on Dark Mode
    if st.session_state.get('dark_mode', False):
        BG_COLOR = "#0F172A" # Slate 900
        TEXT_COLOR = "#F1F5F9" # Slate 100
        CARD_BG = "#1E293B" # Slate 800
        PRIMARY = BLUE_SOFT
        SECONDARY_BG = "#15202D"
    else:
        BG_COLOR = "#FFFFFF" # White
        TEXT_COLOR = "#1F2937" # Dark Grey
        CARD_BG = "#F9FAFB" # Light Grey
        PRIMARY = BLUE_SOFT
        SECONDARY_BG = "#FFFFFF"

    # Custom CSS using unsafe_allow_html=True
    css = f"""
    <style>
        /* Global Background and Text */
        .stApp {{
            background-color: {BG_COLOR};
            color: {TEXT_COLOR};
            font-family: 'Inter', sans-serif;
            transition: all 0.3s;
        }}
        
        /* Main Sidebar Customization */
        [data-testid="stSidebar"] {{
            background-color: {CARD_BG};
            border-right: 1px solid {PRIMARY}1A;
            transition: all 0.3s;
        }}
        
        /* Header and Title Style */
        h1, h2, h3, h4 {{
            color: {PRIMARY};
            font-weight: 700;
        }}
        
        /* Card Styling for Dashboard & Analyzer */
        .stCard, .stAlert, .card-custom {{
            background-color: {CARD_BG};
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 15px;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -2px rgba(0, 0, 0, 0.06);
            border: 1px solid {PRIMARY}20;
            transition: all 0.3s;
        }}
        .card-custom:hover {{
            box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -4px rgba(0, 0, 0, 0.1);
            transform: translateY(-2px);
        }}

        /* Buttons and Primary elements */
        .stButton>button {{
            background-color: {PRIMARY};
            color: white;
            border-radius: 8px;
            border: none;
            padding: 10px 15px;
            font-weight: 600;
            transition: all 0.3s;
        }}
        .stButton>button:hover {{
            background-color: #3A7CCB;
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
        }}
        
        /* Custom Colors for specific sections */
        .bg-pastel-blue {{ background-color: {PASTEL_BLUE}; color: {TEXT_COLOR}; }}
        .bg-pastel-pink {{ background-color: {PASTEL_PINK}; color: {TEXT_COLOR}; }}
        .bg-pastel-green {{ background-color: {PASTEL_GREEN}; color: {TEXT_COLOR}; }}
        
        /* Responsive Grid Simulation */
        .stExpander {{
            border-radius: 8px;
            border: 1px solid {PRIMARY}20;
        }}

        /* Dark Mode Toggle Position in Settings */
        .dark-mode-container {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 10px 0;
        }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)
    
# --- 5. AUTHENTICATION ---

def auth_page():
    st.title("SkinovaAi - Welcome")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Login")
        with st.form("login_form"):
            login_email = st.text_input("Email", key='login_email')
            login_password = st.text_input("Password", type="password", key='login_password')
            login_button = st.form_submit_button("Log In")

            if login_button:
                user_match = st.session_state.users[
                    (st.session_state.users['email'] == login_email) & 
                    (st.session_state.users['password'] == login_password)
                ]
                if not user_match.empty:
                    st.session_state.logged_in = True
                    st.session_state.current_user_email = login_email
                    st.session_state.page = 'dashboard'
                    st.rerun()
                else:
                    st.error("Invalid email or password.")
    
    with col2:
        st.subheader("Signup")
        with st.form("signup_form"):
            signup_name = st.text_input("Full Name", key='signup_name')
            signup_email = st.text_input("Email", key='signup_email_input')
            signup_password = st.text_input("Password", type="password", key='signup_password_input')
            referral_code_input = st.text_input("Referral Code (Optional)", key='referral_code_input')
            signup_button = st.form_submit_button("Sign Up")

            if signup_button:
                if st.session_state.users['email'].str.contains(signup_email).any():
                    st.error("User with this email already exists.")
                elif not signup_email or not signup_password or not signup_name:
                    st.error("Please fill in all required fields.")
                else:
                    new_user_data = {
                        'email': signup_email,
                        'password': signup_password,
                        'name': signup_name,
                        'plan': 'Free',
                        'referral_code': f"SKIN_{random.randint(1000, 9999)}",
                        'referred_by': referral_code_input if referral_code_input else None,
                        'referral_points': 0,
                        'academy_progress': {'Cleansing': False, 'Anti-aging': False, 'Acne-care': False, 'Diet': False, 'Mental Health': False}
                    }
                    
                    # Referral logic
                    if referral_code_input:
                        referrer_match = st.session_state.users[st.session_state.users['referral_code'] == referral_code_input]
                        if not referrer_match.empty:
                            referrer_idx = referrer_match.index[0]
                            st.session_state.users.loc[referrer_idx, 'referral_points'] += 50 # Give referrer 50 points
                            st.success(f"Signed up! You were referred. Referrer earned 50 points.")
                        else:
                            st.warning("Referral code invalid, continuing signup.")
                    
                    st.session_state.users.loc[len(st.session_state.users)] = new_user_data
                    st.success("Account created successfully! Please log in.")
                    
                    # Clear inputs
                    st.session_state.login_email = signup_email
                    st.session_state.login_password = signup_password
                    st.session_state.page = 'login'
                    st.rerun()

# --- 6. PAGE IMPLEMENTATIONS ---

def page_dashboard(user):
    st.header(f"Welcome back, {user['name']} 👋")
    st.caption(f"Your Current Plan: **{user['plan']}**")
    
    st.markdown("---")
    
    col1, col2, col3 = st.columns(3)
    
    # Quick Skin Analysis shortcut
    with col1:
        st.markdown(f'<div class="card-custom bg-pastel-blue" onclick="streamlit_set_page(\'analyzer\')">', unsafe_allow_html=True)
        st.subheader("🔬 Quick Analysis")
        st.write("Upload a photo for instant skin feedback.")
        if st.button("Start Analysis", key="dash_analyze"):
            set_page('analyzer')
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
        
    # Academy learning progress
    progress_data = user['academy_progress']
    completed_count = sum(progress_data.values())
    total_count = len(progress_data)
    progress_percent = int((completed_count / total_count) * 100)
    
    with col2:
        st.markdown(f'<div class="card-custom bg-pastel-green">', unsafe_allow_html=True)
        st.subheader("📚 Academy Progress")
        st.write(f"Modules Completed: **{completed_count} / {total_count}**")
        st.progress(progress_percent)
        if st.button("Continue Learning", key="dash_academy"):
            set_page('academy')
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    # Forum trending questions
    trending_post = st.session_state.forum_posts.sort_values(by='upvotes', ascending=False).iloc[0]
    
    with col3:
        st.markdown(f'<div class="card-custom bg-pastel-pink">', unsafe_allow_html=True)
        st.subheader("💬 Trending Topic")
        st.write(f"**{trending_post['title']}**")
        st.write(f"Upvotes: {trending_post['upvotes']}")
        if st.button("View Post", key="dash_forum"):
            set_page('forum')
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("---")
    
    # Upcoming Consultation Booking & Referrals (bottom row)
    
    col4, col5 = st.columns(2)
    
    with col4:
        st.subheader("📅 Upcoming Consultations")
        user_bookings = st.session_state.bookings[st.session_state.bookings['user_email'] == user['email']]
        if not user_bookings.empty:
            latest_booking = user_bookings.iloc[-1]
            st.info(f"You have a **{latest_booking['type']}** consultation with **{latest_booking['expert_name']}** on **{latest_booking['date_time']}**.")
        else:
            st.info("No upcoming bookings.")
        if st.button("Book Now", key="dash_consult"):
            set_page('consult')
            st.rerun()
            
    with col5:
        st.subheader("🌟 Referral Rewards")
        st.write(f"Current Points: **{user['referral_points']}**")
        st.write("Refer friends to earn discounts!")
        if st.button("Go to Referrals", key="dash_referral"):
            set_page('referrals')
            st.rerun()

# --- Skin Analyzer ---

def page_analyzer(user):
    st.header("Skin Analyzer & History")
    
    user_email = user['email']
    user_history = st.session_state.analysis_history[st.session_state.analysis_history['user_email'] == user_email]
    
    st.markdown("---")
    
    # --- A. New Analysis ---
    st.subheader("Upload Face Photo for AI Analysis (Mock)")
    
    uploaded_file = st.file_uploader("Choose a photo...", type=["jpg", "jpeg", "png"])

    if uploaded_file is not None:
        
        # Mock AI Analysis Logic
        if st.button("Analyze Photo", key="run_analysis"):
            with st.spinner("Analyzing image and calculating skin metrics..."):
                time.sleep(2) # Simulate AI processing time
                
                # Mock Results Generation
                skin_type = random.choice(['Oily', 'Dry', 'Normal', 'Combination'])
                acne_level = random.choice(['Low', 'Moderate', 'High'])
                wrinkle_level = random.choice(['Low', 'Moderate', 'High'])
                
                # Convert uploaded file to base64 for 'history' storage (mock persistence)
                bytes_data = uploaded_file.getvalue()
                b64_image = base64.b64encode(bytes_data).decode('utf-8')
                
                # Save to History
                new_analysis = {
                    'user_email': user_email,
                    'date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'image_b64': b64_image,
                    'skin_type': skin_type,
                    'acne_level': acne_level,
                    'wrinkle_level': wrinkle_level
                }
                
                st.session_state.analysis_history.loc[len(st.session_state.analysis_history)] = new_analysis
                user_history = st.session_state.analysis_history[st.session_state.analysis_history['user_email'] == user_email] # Reload
                
                st.success("Analysis Complete!")
                
            st.subheader("Analysis Results")
            st.markdown(f"**Skin Type:** <span style='color:{BLUE_SOFT}'>{skin_type}</span>", unsafe_allow_html=True)
            st.markdown(f"**Acne Level:** <span style='color:{'red' if acne_level == 'High' else 'green'}'>{acne_level}</span>", unsafe_allow_html=True)
            st.markdown(f"**Wrinkle Level:** <span style='color:{'orange' if wrinkle_level == 'High' else 'green'}'>{wrinkle_level}</span>", unsafe_allow_html=True)
            
            st.subheader("Product Recommendations")
            rec_list = PRODUCT_RECOMMENDATIONS.get(skin_type, ['General Gentle Cleanser', 'Daily Moisturizer'])
            for item in rec_list:
                st.markdown(f"- {item}")
    
    st.markdown("---")
    
    # --- B. History and Comparison ---
    st.subheader("Analysis History")

    if user_history.empty:
        st.info("No analysis history found. Upload your first photo!")
    else:
        # Display history in a clean table format
        display_history = user_history[['date', 'skin_type', 'acne_level', 'wrinkle_level']].rename(
            columns={'date': 'Date', 'skin_type': 'Skin Type', 'acne_level': 'Acne', 'wrinkle_level': 'Wrinkles'}
        )
        st.dataframe(display_history, use_container_width=True, hide_index=True)

        # Comparison Feature
        st.subheader("Compare Analyses")
        analysis_dates = user_history['date'].tolist()
        
        if len(analysis_dates) >= 2:
            col_a, col_b = st.columns(2)
            
            with col_a:
                analysis_a_date = st.selectbox("Select Analysis A", analysis_dates, index=len(analysis_dates)-1, key='comp_a')
            with col_b:
                analysis_b_date = st.selectbox("Select Analysis B", analysis_dates, index=len(analysis_dates)-2, key='comp_b')
                
            if analysis_a_date != analysis_b_date:
                a_data = user_history[user_history['date'] == analysis_a_date].iloc[0]
                b_data = user_history[user_history['date'] == analysis_b_date].iloc[0]

                st.markdown("### Comparison Results")
                col_c, col_d = st.columns(2)

                # Helper to display data in comparison format
                def display_comparison(col, data, label):
                    col.subheader(label)
                    # Convert base64 back to image for display
                    try:
                        img_data = base64.b64decode(data['image_b64'])
                        img = Image.open(BytesIO(img_data))
                        col.image(img, caption=label, use_column_width=True)
                    except:
                        col.warning("Image could not be loaded.")
                        
                    col.markdown(f"**Type:** {data['skin_type']}")
                    col.markdown(f"**Acne:** {data['acne_level']}")
                    col.markdown(f"**Wrinkles:** {data['wrinkle_level']}")

                with col_c:
                    display_comparison(col_c, a_data, analysis_a_date)

                with col_d:
                    display_comparison(col_d, b_data, analysis_b_date)
            else:
                st.warning("Please select two different analysis dates for comparison.")
        elif len(analysis_dates) == 1:
            st.info("You need at least two analyses to use the comparison feature.")

# --- Academy (Learning Hub) ---

def page_academy(user):
    st.header("Academy: Learning Hub")
    
    user_progress = user['academy_progress']
    user_email = user['email']
    
    completed_count = sum(user_progress.values())
    total_count = len(user_progress)
    progress_percent = int((completed_count / total_count) * 100)

    st.subheader("Your Learning Progress")
    st.progress(progress_percent, text=f"{completed_count}/{total_count} Modules Completed")
    st.markdown("---")

    selected_category = st.selectbox("Select a Learning Module", list(ACADEMY_CONTENT.keys()), key='academy_cat')
    content = ACADEMY_CONTENT[selected_category]
    is_completed = user_progress[selected_category]

    st.subheader(f"Module: {selected_category}")
    
    # Status Indicator
    if is_completed:
        st.success("✅ Module Completed")
    else:
        st.warning("⏳ Module Pending")
    
    tab1, tab2, tab3 = st.tabs(["Video Lesson", "Article", "Quiz"])

    with tab1:
        st.subheader("Video Lesson")
        st.video(content['link'])

    with tab2:
        st.subheader("In-Depth Article")
        st.markdown(content['article'])
        
    with tab3:
        st.subheader("Module Quiz")
        st.info("Test your knowledge! Score 100% to mark the module as complete.")
        
        quiz_data = content['quiz']
        quiz_score = 0
        total_questions = len(quiz_data)
        
        with st.form(f"quiz_form_{selected_category}"):
            user_answers = {}
            for i, (q_key, q_data) in enumerate(quiz_data.items()):
                user_answers[q_key] = st.radio(
                    f"**{i+1}.** {q_data['text']}", 
                    q_data['options'], 
                    key=f"{selected_category}_{q_key}"
                )
            
            submit_quiz = st.form_submit_button("Submit Quiz")
            
            if submit_quiz:
                correct_answers = 0
                for q_key, q_data in quiz_data.items():
                    if user_answers[q_key] == q_data['answer']:
                        correct_answers += 1
                
                final_score = int((correct_answers / total_questions) * 100)
                
                st.session_state.quiz_scores.loc[len(st.session_state.quiz_scores)] = {
                    'user_email': user_email,
                    'quiz_category': selected_category,
                    'score': final_score,
                    'date': datetime.now().strftime("%Y-%m-%d")
                }
                
                st.subheader(f"Your Score: {final_score}%")
                if final_score == 100 and not is_completed:
                    st.success("🎉 Congratulations! You passed the quiz and completed the module.")
                    user_progress[selected_category] = True
                    update_user_data('academy_progress', user_progress)
                    st.rerun()
                elif final_score == 100:
                    st.info("You already completed this module, great score again!")
                else:
                    st.error("Keep practicing! You need 100% to complete the module.")
                    st.markdown(f"Correct: {correct_answers} / {total_questions}")

    st.markdown("---")
    st.subheader("Quiz History")
    quiz_hist = st.session_state.quiz_scores[st.session_state.quiz_scores['user_email'] == user_email]
    if not quiz_hist.empty:
        st.dataframe(quiz_hist[['date', 'quiz_category', 'score']], hide_index=True, use_container_width=True)
    else:
        st.info("No quiz scores recorded yet.")

# --- Community Forum ---

def page_forum(user):
    st.header("Community Forum")
    
    if not is_pro(user):
        st.warning("Upgrade to **Pro** or **Premium** to post new questions in the forum.", icon="🔒")

    # Sidebar for filtering and posting
    with st.sidebar:
        st.subheader("Post New Question")
        if is_pro(user):
            with st.form("new_post_form"):
                post_category = st.selectbox("Category", ['Anti-aging', 'Acne-care', 'Diet', 'General'], key='new_post_cat')
                post_title = st.text_input("Title", key='new_post_title')
                post_content = st.text_area("Content", key='new_post_content')
                
                if st.form_submit_button("Publish Post"):
                    if post_title and post_content:
                        new_id = st.session_state.forum_posts['id'].max() + 1 if not st.session_state.forum_posts.empty else 1
                        new_post = {
                            'id': new_id,
                            'user_email': user['email'],
                            'category': post_category,
                            'title': post_title,
                            'content': post_content,
                            'upvotes': 0,
                            'replies': []
                        }
                        st.session_state.forum_posts.loc[len(st.session_state.forum_posts)] = new_post
                        st.success("Your question has been posted!")
                        st.session_state.forum_current_view = new_id # View the new post
                    else:
                        st.error("Title and content cannot be empty.")
        
        st.subheader("Filter & Search")
        search_query = st.text_input("Search Posts", key='forum_search')
        filter_category = st.selectbox("Filter by Category", ['All'] + ['Anti-aging', 'Acne-care', 'Diet', 'General'], key='forum_filter')

    # Main Content Area
    if 'forum_current_view' not in st.session_state:
        st.session_state.forum_current_view = None
        
    if st.session_state.forum_current_view:
        # --- Post Detail View ---
        post = st.session_state.forum_posts[st.session_state.forum_posts['id'] == st.session_state.forum_current_view].iloc[0]
        
        st.button("← Back to List", on_click=lambda: st.session_state.update(forum_current_view=None))
        st.title(post['title'])
        st.caption(f"Category: **{post['category']}** | Posted by: **{post['user_email'].split('@')[0]}**")
        
        st.markdown(f'<div class="card-custom bg-pastel-blue" style="padding: 20px;">{post["content"]}</div>', unsafe_allow_html=True)
        
        # Upvote/Like functionality (mocked)
        if st.button(f"👍 Upvote ({post['upvotes']})", key=f"upvote_{post['id']}"):
            idx = st.session_state.forum_posts[st.session_state.forum_posts['id'] == post['id']].index[0]
            st.session_state.forum_posts.loc[idx, 'upvotes'] += 1
            st.rerun()

        st.markdown("---")
        
        # Replies Section
        st.subheader("Replies")
        if post['replies']:
            for reply in post['replies']:
                st.markdown(f"""
                <div class="card-custom" style="padding: 15px; margin-left: 20px; border-left: 3px solid {BLUE_SOFT};">
                    <p style="font-weight: 600; margin: 0;">{reply['user']} says:</p>
                    <p style="margin: 5px 0 0 0; font-style: italic;">{reply['text']}</p>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No replies yet. Be the first!")
            
        # Add Reply Form
        st.subheader("Add a Reply")
        with st.form(f"reply_form_{post['id']}"):
            reply_text = st.text_area("Your Reply", key=f"reply_text_{post['id']}")
            
            if st.form_submit_button("Submit Reply"):
                if reply_text:
                    idx = st.session_state.forum_posts[st.session_state.forum_posts['id'] == post['id']].index[0]
                    new_reply = {'user': user['name'], 'text': reply_text}
                    
                    # Append new reply to the list in the DataFrame
                    replies = st.session_state.forum_posts.loc[idx, 'replies']
                    replies.append(new_reply)
                    st.session_state.forum_posts.loc[idx, 'replies'] = replies
                    st.success("Reply posted!")
                    st.rerun()
                else:
                    st.error("Reply cannot be empty.")
            
    else:
        # --- Post List View ---
        st.subheader("All Questions")
        
        filtered_posts = st.session_state.forum_posts
        
        if filter_category != 'All':
            filtered_posts = filtered_posts[filtered_posts['category'] == filter_category]
            
        if search_query:
            filtered_posts = filtered_posts[
                filtered_posts['title'].str.contains(search_query, case=False) |
                filtered_posts['content'].str.contains(search_query, case=False)
            ]
            
        if filtered_posts.empty:
            st.info("No posts match your search or filter criteria.")
        else:
            # Sort by upvotes (trending)
            filtered_posts = filtered_posts.sort_values(by='upvotes', ascending=False)
            
            for _, post in filtered_posts.iterrows():
                col_post_1, col_post_2 = st.columns([4, 1])
                
                with col_post_1:
                    st.markdown(f"#### [{post['title']}]", unsafe_allow_html=True)
                    st.caption(f"Category: {post['category']} | Replies: {len(post['replies'])}")
                
                with col_post_2:
                    st.markdown(f"**{post['upvotes']}** Upvotes")
                    if st.button("View", key=f"view_post_{post['id']}"):
                        st.session_state.forum_current_view = post['id']
                        st.rerun()
                st.markdown("---")
            

# --- Consult an Expert ---

def page_consult(user):
    st.header("Consult an Expert")
    st.caption("Book a session with a certified dermatologist or skin health coach.")
    
    st.markdown("---")
    
    # Mock Experts and slots
    EXPERTS = {
        'Dr. Evelyn Reed (Dermatologist)': 'Premium',
        'Coach Maya (Skin Coach)': 'Pro',
        'Nurse Ben (Acne Specialist)': 'Free'
    }
    
    # --- Booking System ---
    st.subheader("Book a Session")
    
    with st.form("booking_form"):
        st.markdown("**1. Select Expert & Type**")
        expert_options = [f"{name} (Plan: {plan})" for name, plan in EXPERTS.items() if user['plan'] in ['Premium', 'Pro'] or plan == 'Free']
        
        selected_expert_str = st.selectbox("Expert", expert_options, key='booking_expert')
        selected_expert_name = selected_expert_str.split('(')[0].strip()
        
        selected_type = st.radio("Consultation Type", ['Video Call', 'Chat'], key='booking_type')

        st.markdown("**2. Select Date & Time**")
        selected_date = st.date_input("Date", datetime.now(), min_value=datetime.now())
        selected_time = st.time_input("Time", datetime.now().time())
        
        # Check plan eligibility
        expert_plan_required = EXPERTS.get(selected_expert_name, 'Free')
        
        can_book = (
            (expert_plan_required == 'Free') or 
            (expert_plan_required == 'Pro' and is_pro(user)) or 
            (expert_plan_required == 'Premium' and is_premium(user))
        )
        
        submit_booking = st.form_submit_button("Confirm Booking")
        
        if submit_booking:
            if not can_book:
                st.error(f"You need the **{expert_plan_required}** plan to book a session with {selected_expert_name}.")
            else:
                date_time_str = f"{selected_date} at {selected_time.strftime('%H:%M')}"
                new_booking = {
                    'user_email': user['email'],
                    'date_time': date_time_str,
                    'type': selected_type,
                    'expert_name': selected_expert_name
                }
                st.session_state.bookings.loc[len(st.session_state.bookings)] = new_booking
                st.success(f"Booking confirmed with {selected_expert_name} for {date_time_str} ({selected_type}).")
                st.rerun()

    st.markdown("---")
    
    # --- Live Chat (Premium Feature) ---
    st.subheader("Premium Live Chat")
    
    if is_premium(user):
        st.success("You have access to 24/7 Live Chat with a Dermatologist!")
        st.info("Mock Chat System:")
        
        if 'mock_chat_history' not in st.session_state:
            st.session_state.mock_chat_history = [
                {"role": "Derm", "text": "Welcome! I'm Dr. Evelyn. How can I help you with your skin today?"}
            ]
            
        chat_container = st.container(height=300)
        
        with chat_container:
            for message in st.session_state.mock_chat_history:
                if message['role'] == 'Derm':
                    st.chat_message("assistant", avatar="🧑‍⚕️").write(message['text'])
                else:
                    st.chat_message("user", avatar="👤").write(message['text'])
        
        user_input = st.chat_input("Ask a question to the Dermatologist...")
        
        if user_input:
            st.session_state.mock_chat_history.append({"role": "User", "text": user_input})
            # Mock Dermatologist Response
            with st.spinner("Dermatologist is typing..."):
                time.sleep(1)
                mock_response = "Thank you for sharing. Based on what you've described, I recommend checking your routine for potential irritants. Specifically, try incorporating a gentle barrier repair cream every evening. For a more detailed plan, please book a video call."
                st.session_state.mock_chat_history.append({"role": "Derm", "text": mock_response})
            st.rerun()
            
    else:
        st.warning("🔒 Upgrade to **Premium** for 24/7 Live Chat with a Dermatologist.", icon="🔒")
        if st.button("View Premium Plans", key="chat_to_pricing"):
            set_page('pricing')
            st.rerun()

# --- Subscription & Monetization ---

def page_pricing(user):
    st.header("Subscription Plans")
    st.caption(f"Your current plan: **{user['plan']}**")

    # Plan Data
    PLANS = {
        'Free': {
            'price': '$0/mo',
            'features': ['Limited Skin Analyzer', 'Partial Academy Access', 'View Forum Posts', 'Nurse Consultations (Limited)'],
            'color': PASTEL_BLUE
        },
        'Pro': {
            'price': '$19/mo',
            'features': ['Full Skin Analyzer & History', 'Full Academy Access', 'Forum Posting & Upvoting', 'Skin Coach Consultations'],
            'color': PASTEL_GREEN
        },
        'Premium': {
            'price': '$49/mo',
            'features': ['ALL Pro Features', 'Expert Consultation (Dermatologist)', '24/7 Live Chat', 'Future Skin Prediction (Mock AR)'],
            'color': PASTEL_PINK
        }
    }

    cols = st.columns(3)

    for i, (plan_name, data) in enumerate(PLANS.items()):
        with cols[i]:
            
            # Use custom HTML for attractive pricing cards
            st.markdown(f"""
            <div class="card-custom" style="background-color: {data['color']}; text-align: center; padding: 25px;">
                <h3 style="color: {BLUE_SOFT}; margin-top: 0;">{plan_name}</h3>
                <h1 style="color: {TEXT_COLOR}; margin: 5px 0 15px 0;">{data['price']}</h1>
                
                <ul style="list-style-type: none; padding: 0; text-align: left;">
                    {''.join([f'<li style="margin-bottom: 8px;">✅ {f}</li>' for f in data['features']])}
                </ul>
            """, unsafe_allow_html=True)
            
            # Button Logic
            if user['plan'] == plan_name:
                st.button("Current Plan", disabled=True, key=f"plan_{plan_name}_current")
            elif plan_name == 'Free':
                st.button("Downgrade to Free", key=f"plan_{plan_name}_downgrade")
            else:
                if st.button(f"Upgrade to {plan_name}", key=f"plan_{plan_name}_upgrade"):
                    st.session_state.checkout_plan = plan_name
                    st.session_state.page = 'checkout'
                    st.rerun()
                    
            st.markdown("</div>", unsafe_allow_html=True)

# --- Mock Checkout Page (Stripe Sandbox) ---

def page_checkout():
    plan_name = st.session_state.get('checkout_plan', 'Pro')
    st.header(f"Checkout: {plan_name} Plan")
    st.caption("Mock Payment Gateway (Stripe Sandbox Simulation)")

    with st.form("payment_form"):
        st.subheader("Payment Details")
        st.text_input("Card Number", value="4242 4242 4242 4242", disabled=True)
        col1, col2 = st.columns(2)
        with col1:
            st.text_input("Expiry Date (MM/YY)", value="12/26", disabled=True)
        with col2:
            st.text_input("CVC", value="123", disabled=True, type='password')
        
        st.markdown("---")
        
        st.checkbox("Save card for future payments", value=True, disabled=True)
        
        if st.form_submit_button(f"Pay ${PLANS[plan_name]['price'].replace('/mo', '').replace('$', '')} and Get {plan_name}"):
            with st.spinner("Processing payment..."):
                time.sleep(2)
                update_user_data('plan', plan_name)
                st.success(f"Payment successful! You are now a **{plan_name}** user.")
                del st.session_state.checkout_plan
                st.session_state.page = 'dashboard'
                st.rerun()

# --- Referral & Rewards ---

def page_referrals(user):
    st.header("Referral & Rewards")
    st.caption("Share the skin love and earn points for subscription discounts!")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Your Referral Code")
        st.code(user['referral_code'])
        
        # Mock copy to clipboard functionality
        st.markdown(f"Share this link: `https://skinova.ai/signup?ref={user['referral_code']}`")
        st.info("Mock: In a real app, this would be a copyable link.")
        
    with col2:
        st.subheader("Your Points & Status")
        # Calculate number of successful referrals
        referred_count = st.session_state.users[st.session_state.users['referred_by'] == user['referral_code']].shape[0]
        
        st.metric("Current Points", user['referral_points'], delta=f"Total Referrals: {referred_count}")

    st.markdown("---")
    
    st.subheader("Redeem Points")
    st.write(f"100 Points = $10 Discount. You can redeem a maximum of ${int(user['referral_points'] / 100) * 10}.")
    
    points_to_redeem = st.slider("Select Points to Redeem (in 100 increments)", 
                                 min_value=0, 
                                 max_value=int(user['referral_points'] / 100) * 100, 
                                 step=100, 
                                 key='redeem_slider')
                                 
    if st.button("Redeem Now"):
        if points_to_redeem > 0:
            discount_amount = (points_to_redeem / 100) * 10
            
            # Apply update to user points
            new_points = user['referral_points'] - points_to_redeem
            update_user_data('referral_points', new_points)
            
            st.success(f"Successfully redeemed **{points_to_redeem} points** for a **${discount_amount:.2f} subscription discount**! Points remaining: {new_points}.")
            st.rerun()
        else:
            st.warning("Please select points to redeem.")


# --- Diet & Mental Health Section ---

def page_diet():
    st.header("Diet & Mental Health Section")
    st.caption("Nourish your skin from the inside out.")
    
    tab_diet, tab_mental = st.tabs(["Custom Diet Plan", "Mental Well-being"])
    
    with tab_diet:
        st.subheader("Personalized Diet Suggestion (Mock)")
        with st.form("diet_form"):
            st.markdown("Enter your current health details to get a mock personalized recommendation.")
            skin_concern = st.selectbox("Primary Skin Concern", ['Acne', 'Dryness/Eczema', 'Anti-aging', 'Redness'], key='diet_concern')
            dietary_restriction = st.multiselect("Dietary Restrictions", ['Gluten-free', 'Dairy-free', 'Vegan', 'Keto'], key='diet_restriction')
            hydration = st.slider("Daily Water Intake (Glasses)", 1, 12, 8, key='diet_water')
            
            if st.form_submit_button("Generate Plan"):
                st.subheader("Your Mock Diet Plan")
                
                # Mock AI Plan Generation
                if skin_concern == 'Acne':
                    st.success("Focus: Anti-inflammatory foods (Omega-3s).")
                    st.markdown("""
                        - **Avoid:** High glycemic index foods (white bread, sugar) and excessive dairy (if not restricted).\n
                        - **Include:** Fatty fish (salmon), nuts, seeds, and green tea.
                    """)
                elif skin_concern == 'Dryness/Eczema':
                    st.success("Focus: Hydration and Healthy Fats.")
                    st.markdown("""
                        - **Avoid:** Excessive caffeine and alcohol.\n
                        - **Include:** Avocado, olive oil, and plenty of water (you drink $ {hydration} glasses—keep it up!).
                    """)
                else:
                    st.info("General Plan: Balanced whole foods, rich in antioxidants.")

    with tab_mental:
        st.subheader("Meditation & Stress Management")
        st.write("Stress dramatically impacts skin health. Use these embedded resources to manage stress.")
        
        st.markdown("---")
        
        st.info("Guided Meditation (5-Minute Break)")
        st.video('https://www.youtube.com/embed/inpFGEy5w-8')
        
        st.info("Deep Breathing Exercise")
        st.video('https://www.youtube.com/embed/UXM-rKzJ7h8')
        
        st.markdown("---")
        
        st.subheader("Mindfulness Tips")
        st.markdown("""
            - Schedule 15 minutes of quiet time daily.
            - Practice 'skin gratitude' during your skincare routine.
            - Ensure 7-9 hours of consistent sleep.
        """)

# --- Settings & Extra Fun Features ---

def page_settings(user):
    st.header("Settings & Extras")
    
    st.subheader("Profile")
    st.write(f"Name: **{user['name']}**")
    st.write(f"Email: **{user['email']}**")
    st.write(f"Plan: **{user['plan']}**")
    st.caption("Note: For simplicity, user details cannot be edited in this mock app.")

    st.markdown("---")
    
    # Dark Mode Toggle
    st.subheader("App Appearance")
    is_dark = st.session_state.get('dark_mode', False)
    
    if st.checkbox("Enable Dark Mode", value=is_dark, key='dark_mode_toggle'):
        st.session_state.dark_mode = True
    else:
        st.session_state.dark_mode = False
        
    st.rerun() # Rerun to apply new CSS immediately

    st.markdown("---")
    
    # Voice-based Skin Tips (Mock)
    st.subheader("🔊 Voice-based Skin Tips")
    st.caption("Ask our Mock AI for a quick tip (e.g., 'What is the best way to clean my face?')")
    
    tip_input = st.text_input("Type your voice command query here...", key='voice_tip_query')
    
    if st.button("Record/Ask for Tip (Mock)"):
        if tip_input:
            with st.spinner("Analyzing voice tone and generating personalized tip..."):
                time.sleep(1.5)
                # Mock AI logic based on keywords
                if 'clean' in tip_input.lower() or 'wash' in tip_input.lower():
                    tip_response = "Voice Tip: We suggest trying the 'double cleanse' method, especially in the evening, to effectively remove sunscreen and environmental pollutants."
                elif 'moisturizer' in tip_input.lower():
                    tip_response = "Voice Tip: Always apply your moisturizer to slightly damp skin to lock in maximum hydration!"
                else:
                    tip_response = "Voice Tip: For general skin health, remember to apply a broad-spectrum SPF 30+ every single morning, rain or shine!"
                    
                st.info(f"Mock AI Response: **{tip_response}**")
        else:
            st.warning("Please type a question for the mock AI.")

    st.markdown("---")

    # Future AR Try-On Page (Placeholder)
    st.subheader("✨ Future AR Try-On")
    st.markdown(f"""
    <div class="card-custom bg-pastel-pink" style="text-align: center; padding: 30px;">
        <h4>AR Try-On Placeholder</h4>
        <p>This is where our future Augmented Reality feature will allow you to virtually try on makeup and simulate future skin changes based on our recommended routines.</p>
        <p><b>Status: Coming Soon!</b></p>
    </div>
    """, unsafe_allow_html=True)


# --- 7. MAIN APP EXECUTION ---

def main():
    # 1. Initialize State and Apply Styles
    st.set_page_config(page_title="SkinovaAi", layout="wide", initial_sidebar_state="expanded")
    init_session_state()
    set_app_styles() # Apply custom CSS
    
    if st.session_state.logged_in:
        user = get_current_user_data()
        
        # 2. Sidebar Navigation
        with st.sidebar:
            st.title("SkinovaAi")
            
            # Nav items
            PAGES = {
                'dashboard': '🏠 Dashboard',
                'analyzer': '🔬 Skin Analyzer',
                'academy': '📚 Academy',
                'forum': '💬 Community Forum',
                'consult': '📅 Consult an Expert',
                'pricing': '💰 Plans & Pricing',
                'referrals': '🌟 Referrals',
                'diet': '🍎 Diet & Health',
                'settings': '⚙️ Settings'
            }
            
            for page_key, page_title in PAGES.items():
                is_selected = st.session_state.page == page_key
                st.markdown(f"""
                <div style="cursor: pointer; padding: 10px 15px; border-radius: 8px; margin-bottom: 5px; background-color: {'#4A90E220' if is_selected else 'transparent'}; font-weight: {'600' if is_selected else '400'}; color: {'#4A90E2' if is_selected else (st.session_state.dark_mode and '#F1F5F9' or '#1F2937')};" 
                     onclick="window.parent.postMessage({{streamlit: {{command: 'SET_PAGE', payload: '{page_key}'}}}}, '*')">
                     {page_title}
                </div>
                """, unsafe_allow_html=True)

            st.markdown("---")
            
            # Logout
            if st.button("Log Out", use_container_width=True):
                st.session_state.logged_in = False
                st.session_state.current_user_email = None
                st.session_state.page = 'login'
                st.rerun()
                
            st.markdown(f"<p style='text-align: center; font-size: 0.8em; opacity: 0.7;'>User: {user['email'].split('@')[0]}</p>", unsafe_allow_html=True)

        # 3. Page Routing
        if st.session_state.page == 'dashboard':
            page_dashboard(user)
        elif st.session_state.page == 'analyzer':
            page_analyzer(user)
        elif st.session_state.page == 'academy':
            page_academy(user)
        elif st.session_state.page == 'forum':
            page_forum(user)
        elif st.session_state.page == 'consult':
            page_consult(user)
        elif st.session_state.page == 'pricing':
            page_pricing(user)
        elif st.session_state.page == 'checkout':
            page_checkout()
        elif st.session_state.page == 'referrals':
            page_referrals(user)
        elif st.session_state.page == 'diet':
            page_diet()
        elif st.session_state.page == 'settings':
            page_settings(user)
        
    else:
        # 4. Authentication Page
        auth_page()

# --- Streamlit Message Handler for Custom Router ---
# This JavaScript is injected to allow the custom sidebar buttons to change the st.session_state.page
# Streamlit does not officially support custom JS for navigation, so this is a robust mock solution.

js_router = """
<script>
    const setPage = (pageName) => {
        window.parent.postMessage({
            streamlit: {
                command: 'SET_PAGE',
                payload: pageName
            }
        }, '*');
    };
    
    // Global function for custom HTML elements (e.g., dashboard card shortcut)
    window.streamlit_set_page = function(pageName) {
        setPage(pageName);
    }
</script>
"""
st.components.v1.html(js_router, height=0)

# Check for custom message and reroute
if 'SET_PAGE' in st.query_params:
    page_to_set = st.query_params['SET_PAGE'][0]
    st.session_state.page = page_to_set
    # Clear the param to avoid infinite reruns
    st.query_params.clear()
    st.experimental_rerun()
    
if __name__ == "__main__":
    main()
