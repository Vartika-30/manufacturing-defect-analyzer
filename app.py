import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Defect Pie Chart", layout="wide")

st.title("📊 **Defect Analysis Dashboard**")
st.markdown("**Upload CSV → Instant Pie Chart + Action Plan**")

# File upload
uploaded_file = st.file_uploader("📁 Upload Production CSV", type="csv")

if uploaded_file is not None:
    # Load and clean data
    df = pd.read_csv(uploaded_file)
    st.success(f"✅ Analyzed {len(df):,} records")
    
    # Auto-create defect status (handles ANY column names)
    df['Status'] = 'Non-Defective'
    if 'Defect_Count' in df.columns:
        df.loc[df['Defect_Count'] > 0, 'Status'] = 'Defective'
    elif 'Defect_Type' in df.columns:
        df.loc[df['Defect_Type'].notna() & (df['Defect_Type'] != 'None'), 'Status'] = 'Defective'
    
    # PIE CHART MAGIC ✨
    status_counts = df['Status'].value_counts()
    fig_pie = px.pie(values=status_counts.values, 
                     names=status_counts.index,
                     title="**Defect Distribution**",
                     hole=0.4,  # Donut style
                     color_discrete_map={
                         'Non-Defective': '#10B981',  # Green
                         'Defective': '#EF4444'       # Red
                     })
    fig_pie.update_traces(textposition='inside', textinfo='percent+label')
    st.plotly_chart(fig_pie, use_container_width=True)
    
    # PERCENTAGES TABLE
    st.subheader("📈 **Detailed Percentages**")
    total = len(df)
    percentages = pd.DataFrame({
        'Category': status_counts.index,
        'Count': status_counts.values,
        'Percentage': (status_counts.values / total * 100).round(1)
    })
    st.dataframe(percentages, use_container_width=True)
    
    # 3-POINT ACTION PLAN 🎯
    defect_pct = (status_counts.get('Defective', 0) / total) * 100
    
    st.markdown("---")
    st.markdown("### 🚨 **3-Point Action Plan**")
    
    col1, col2, col3 = st.columns(3)
    
    if defect_pct > 10:
        # CRITICAL
        col1.error("**1. STOP Production**⛔")
        col1.info("Immediate line shutdown")
        col2.error("**2. Root Cause Analysis**🔍")
        col2.info("5-Why analysis NOW")
        col3.error("**3. Quality Alert**📢")
        col3.info("Notify management")
        
    elif defect_pct > 5:
        # WARNING
        col1.warning("**1. Machine Maintenance**🔧")
        col1.info("Check top defect machine")
        col2.warning("**2. Operator Training**👷")
        col2.info("Retrain worst performers")
        col3.warning("**3. Material Check**📦")
        col3.info("Inspect recent batches")
        
    else:
        # GOOD
        col1.success("**1. Maintain Current Process**✅")
        col1.info("Quality targets met")
        col2.success("**2. Monitor Weekly**📊")
        col2.info("Watch for trends")
        col3.success("**3. Share Success**🏆")
        col3.info("Celebrate with team")
    
    # Summary metrics
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    col1.metric("🎯 Target", "< 3%", "Good" if defect_pct < 3 else "Bad")
    col2.metric("📊 Current", f"{defect_pct:.1f}%")
    col3.metric("💰 Daily Loss", f"${defective:.0f}", delta=f"-{defective}")
    
    # Download
    st.download_button("📥 Download Report", df.to_csv(index=False), "defect_report.csv")

st.info("**💡 Sample CSV format:**\nDate,Machine,Defect_Count,Defect_Type")