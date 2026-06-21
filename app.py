import streamlit as st
import time

# 1. Page Configuration (Sets title and a clean wide layout)
st.set_page_config(page_title="AI Text Insights", page_icon="✍️", layout="wide")

# 2. Sidebar Navigation and Branding
st.sidebar.title("⚙️ App Settings")
st.sidebar.markdown("Configure your analysis tools below.")
enable_metrics = st.sidebar.checkbox("Show Advanced Metrics", value=True)
theme_color = st.sidebar.select_slider("Dashboard Density", options=["Compact", "Standard", "Relaxed"], value="Standard")

# 3. Main Header Layout
st.title("✍️ Personal AI Writing Assistant")
st.caption("Analyze your copy, calculate real-time reading metrics, and optimize your content layout instantly.")

# Create clean column partitions for data input vs output
col1, col2 = st.columns([3, 2], gap="large")

with col1:
    st.subheader("📝 Input Your Text Content")
    user_text = st.text_area(
        "Paste your essay, article, or product description here:", 
        height=250, 
        placeholder="Type or paste your text here to begin analysis..."
    )
    
    # Action button with visual loading simulation
    analyze_button = st.button("🚀 Analyze Text Properties", type="primary")

with col2:
    st.subheader("📊 Live Content Analytics")
    
    if analyze_button and user_text.strip():
        with st.spinner("Processing text structure..."):
            time.sleep(0.6) # Simulates backend processing speed
        
        # Calculate raw data string metrics
        char_count = len(user_text)
        word_count = len(user_text.split())
        sentence_count = max(1, user_text.count('.') + user_text.count('!') + user_text.count('?'))
        reading_time = max(1, round(word_count / 200)) # Avg 200 words per minute
        
        # Display professional visual KPIs
        m_col1, m_col2 = st.columns(2)
        m_col1.metric(label="Total Words", value=word_count, delta=f"{char_count} chars")
        m_col2.metric(label="Est. Reading Time", value=f"{reading_time} Min")
        
        if enable_metrics:
            st.markdown("---")
            st.markdown(f"**Structural Breakdown:**")
            st.info(f"🍀 Average Sentence Length: **{round(word_count/sentence_count, 1)}** words.")
            
            # Formulate sample visual data representation
            st.markdown("**Readability Score Distribution**")
            chart_data = {"Sentences": sentence_count, "Words (x10)": word_count/10, "Est. Paragraphs": max(1, user_text.count('\n\n'))}
            st.bar_chart(chart_data)
            
    elif analyze_button and not user_text.strip():
        st.warning("Please paste some text in the left panel before running the analyzer.")
    else:
        st.caption("👈 Enter text and click the analyze button to populate the visual analytics dashboard.")

# 4. Clean Footer Architecture
st.markdown("---")
st.markdown("<center style='opacity:0.5;'>Built with Streamlit & VS Code Engine</center>", unsafe_allow_html=True)
