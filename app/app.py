import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit.components.v1 as components
import pymssql
import warnings
warnings.filterwarnings('ignore')

# ── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title='StreamPulse Analytics',
    page_icon='📺',
    layout='wide',
    initial_sidebar_state='expanded'
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main { background-color: #0e1117; }
    .metric-card {
        background: linear-gradient(135deg, #1e2130, #252840);
        border-radius: 12px;
        padding: 20px;
        border-left: 4px solid #4f8ef7;
        margin-bottom: 10px;
    }
    .metric-value { font-size: 2rem; font-weight: 700; color: #4f8ef7; }
    .metric-label { font-size: 0.85rem; color: #aaa; margin-top: 4px; }
    .section-header {
        font-size: 1.1rem; font-weight: 600;
        color: #e0e0e0; margin: 16px 0 8px 0;
        border-bottom: 1px solid #2d3147; padding-bottom: 6px;
    }
    div[data-testid="stTabs"] button {
        font-size: 0.9rem; font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# ── DB Connection ─────────────────────────────────────────────────────────────
POWERBI_URL = "https://app.powerbi.com/view?r=eyJrIjoiODA1ODAxNGUtYzhmZC00ZjA0LWE4ZjgtNGFhODY3ZjA2MjZkIiwidCI6IjZhYzJhZDA2LTY5MmMtNDY2My1iN2FmLWE5ZmYyYTg2NmQwYyIsImMiOjEwfQ%3D%3D"
DB = dict(server='172.23.160.1', user='etl_user',
          password='Qui23012004.', database='streampulse_dw')

@st.cache_data(ttl=300)
def query(sql):
    conn = pymssql.connect(**DB)
    df = pd.read_sql(sql, conn)
    conn.close()
    return df

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📺 StreamPulse")
    st.markdown("**Analytics Dashboard**")
    st.markdown("---")
    st.markdown("📅 **Data:** Apr 2022 (30 days)")
    st.markdown("🔍 **Search:** Jun–Jul 2022")
    st.markdown("🗄️ **DB:** SQL Server `streampulse_dw`")
    st.markdown("---")
    st.markdown("**Tables**")
    st.markdown("- `fact_view` — 30-day logs")
    st.markdown("- `fact_search` — search logs")
    st.markdown("- `customer_profile` — Customer 360")
    st.markdown("- `customer_rfm` — RFM segments")
    st.markdown("---")
    if st.button("🔄 Refresh Data"):
        st.cache_data.clear()
        st.rerun()

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📊 Overview",
    "👤 Customer 360",
    "🎯 RFM Segments",
    "🔍 Search Analytics",
    "📺 Content Analytics",
    "📈 Power BI",
])

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1 — OVERVIEW
# ═══════════════════════════════════════════════════════════════════════════════
with tab1:
    st.title("📊 StreamPulse — Overview")

    try:
        total_users   = query("SELECT COUNT(DISTINCT user_id) AS n FROM customer_profile")['n'][0]
        total_views   = query("SELECT COUNT(*) AS n FROM fact_view")['n'][0]
        total_searches= query("SELECT COUNT(*) AS n FROM fact_search")['n'][0]
        avg_active    = query("SELECT AVG(CAST(active_days AS FLOAT)) AS n FROM customer_profile")['n'][0]

        col1, col2, col3, col4 = st.columns(4)
        metrics = [
            ("👥 Total Users",    f"{int(total_users):,}",    col1),
            ("▶️ Total Views",    f"{int(total_views):,}",    col2),
            ("🔍 Total Searches", f"{int(total_searches):,}", col3),
            ("📅 Avg Active Days",f"{avg_active:.1f}" if avg_active else "—", col4),
        ]
        for label, value, col in metrics:
            with col:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-value">{value}</div>
                    <div class="metric-label">{label}</div>
                </div>""", unsafe_allow_html=True)

    except Exception as e:
        st.error(f"⚠️ DB error: {e}")

    st.markdown("---")
    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown('<div class="section-header">📊 Total Duration by Category (minutes)</div>', unsafe_allow_html=True)
        cat_df = query("""
            SELECT
                SUM(ISNULL(total_giai_tri, 0))    AS [Giai Tri],
                SUM(ISNULL(total_phim_truyen, 0)) AS [Phim Truyen],
                SUM(ISNULL(total_the_thao, 0))    AS [The Thao],
                SUM(ISNULL(total_thieu_nhi, 0))   AS [Thieu Nhi],
                SUM(ISNULL(total_truyen_hinh, 0)) AS [Truyen Hinh]
            FROM customer_profile
        """)
        cat_melted = cat_df.melt(var_name='Category', value_name='Duration')
        fig = px.bar(cat_melted, x='Category', y='Duration',
                     color='Category', text_auto='.2s',
                     color_discrete_sequence=px.colors.qualitative.Bold)
        fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)',
                          paper_bgcolor='rgba(0,0,0,0)', font_color='#ccc')
        st.plotly_chart(fig, use_container_width=True)

    with col_b:
        st.markdown('<div class="section-header">📅 Daily View Count (30 days)</div>', unsafe_allow_html=True)
        daily_df = query("""
            SELECT view_date, COUNT(*) AS views
            FROM fact_view
            GROUP BY view_date
            ORDER BY view_date
        """)
        fig2 = px.line(daily_df, x='view_date', y='views',
                       color_discrete_sequence=['#4f8ef7'])
        fig2.update_traces(fill='tozeroy', fillcolor='rgba(79,142,247,0.1)')
        fig2.update_layout(plot_bgcolor='rgba(0,0,0,0)',
                           paper_bgcolor='rgba(0,0,0,0)', font_color='#ccc',
                           xaxis_title='', yaxis_title='Views')
        st.plotly_chart(fig2, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2 — CUSTOMER 360
# ═══════════════════════════════════════════════════════════════════════════════
with tab2:
    st.title("👤 Customer 360")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown('<div class="section-header">🎬 Most Watch Category</div>', unsafe_allow_html=True)
        mw_df = query("SELECT most_watch, COUNT(*) AS cnt FROM customer_profile GROUP BY most_watch")
        fig = px.pie(mw_df, names='most_watch', values='cnt',
                     color_discrete_sequence=px.colors.qualitative.Bold, hole=0.4)
        fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', font_color='#ccc',
                          legend=dict(orientation='h', y=-0.2))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<div class="section-header">💪 Activeness</div>', unsafe_allow_html=True)
        act_df = query("SELECT activeness, COUNT(*) AS cnt FROM customer_profile GROUP BY activeness")
        fig = px.pie(act_df, names='activeness', values='cnt',
                     color_discrete_sequence=['#4f8ef7', '#f7944f'], hole=0.4)
        fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', font_color='#ccc',
                          legend=dict(orientation='h', y=-0.2))
        st.plotly_chart(fig, use_container_width=True)

    with col3:
        st.markdown('<div class="section-header">🔗 Clingness Level</div>', unsafe_allow_html=True)
        cl_df = query("""
            SELECT clingness, COUNT(*) AS cnt FROM customer_profile
            GROUP BY clingness
        """)
        order = ['Very High', 'High', 'Medium', 'Low']
        cl_df['clingness'] = pd.Categorical(cl_df['clingness'], categories=order, ordered=True)
        cl_df = cl_df.sort_values('clingness')
        fig = px.bar(cl_df, x='clingness', y='cnt',
                     color='clingness', text_auto=True,
                     color_discrete_sequence=['#2ecc71','#4f8ef7','#f7c94f','#e74c3c'])
        fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)',
                          paper_bgcolor='rgba(0,0,0,0)', font_color='#ccc',
                          xaxis_title='', yaxis_title='Users')
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.markdown('<div class="section-header">🔎 Customer Lookup</div>', unsafe_allow_html=True)

    search_uid = st.text_input("Enter User ID:", placeholder="e.g. AGAAA2807")
    if search_uid:
        profile = query(f"""
            SELECT * FROM customer_profile WHERE user_id = '{search_uid}'
        """)
        rfm = query(f"""
            SELECT segment, RFM_score, R_score, F_score, M_score, most_search
            FROM customer_rfm WHERE user_id = '{search_uid}'
        """)
        if not profile.empty:
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Most Watch", profile['most_watch'].values[0])
            c2.metric("Activeness", profile['activeness'].values[0])
            c3.metric("Clingness", profile['clingness'].values[0])
            c4.metric("Active Days", profile['active_days'].values[0])
            if not rfm.empty:
                c5, c6, c7, c8 = st.columns(4)
                c5.metric("RFM Segment", rfm['segment'].values[0])
                c6.metric("RFM Score", rfm['RFM_score'].values[0])
                c7.metric("Most Search", str(rfm['most_search'].values[0]))
                c8.metric("Taste", profile['taste'].values[0] if 'taste' in profile else "—")
        else:
            st.warning("User not found.")

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 3 — RFM SEGMENTS
# ═══════════════════════════════════════════════════════════════════════════════
with tab3:
    st.title("🎯 RFM Segments")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="section-header">📊 Segment Distribution</div>', unsafe_allow_html=True)
        seg_df = query("SELECT segment, COUNT(*) AS cnt FROM customer_rfm GROUP BY segment")
        color_map = {
            'Champion': '#2ecc71', 'Loyal': '#4f8ef7',
            'Potential': '#f7c94f', 'At Risk': '#e67e22', 'Lost': '#e74c3c'
        }
        fig = px.bar(seg_df.sort_values('cnt', ascending=True),
                     x='cnt', y='segment', orientation='h',
                     color='segment', text_auto=True,
                     color_discrete_map=color_map)
        fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)',
                          paper_bgcolor='rgba(0,0,0,0)', font_color='#ccc',
                          xaxis_title='Users', yaxis_title='')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<div class="section-header">🧮 RFM Score Breakdown</div>', unsafe_allow_html=True)
        rfm_df = query("""
            SELECT segment, AVG(CAST(R_score AS FLOAT)) AS R,
                   AVG(CAST(F_score AS FLOAT)) AS F,
                   AVG(CAST(M_score AS FLOAT)) AS M
            FROM customer_rfm GROUP BY segment
        """)
        fig = go.Figure()
        for _, row in rfm_df.iterrows():
            fig.add_trace(go.Scatterpolar(
                r=[row['R'], row['F'], row['M']],
                theta=['Recency', 'Frequency', 'Monetary'],
                fill='toself',
                name=row['segment'],
                line_color=color_map.get(row['segment'], '#fff')
            ))
        fig.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 5])),
            paper_bgcolor='rgba(0,0,0,0)', font_color='#ccc', height=380
        )
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.markdown('<div class="section-header">📋 Sample Users by Segment</div>', unsafe_allow_html=True)
    seg_filter = st.selectbox("Filter by segment:", ['All', 'Champion', 'Loyal', 'Potential', 'At Risk', 'Lost'])
    where = f"WHERE segment = '{seg_filter}'" if seg_filter != 'All' else ""
    tbl = query(f"""
        SELECT TOP 50 user_id, segment, RFM_score, R_score, F_score, M_score,
               active_days, total_duration, most_watch, clingness, most_search
        FROM customer_rfm {where}
        ORDER BY RFM_score DESC
    """)
    st.dataframe(tbl, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 4 — SEARCH ANALYTICS
# ═══════════════════════════════════════════════════════════════════════════════
with tab4:
    st.title("🔍 Search Analytics")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="section-header">🔥 Top 20 Keywords</div>', unsafe_allow_html=True)
        kw_df = query("""
            SELECT TOP 20 keyword, COUNT(*) AS cnt
            FROM fact_search
            WHERE keyword IS NOT NULL
            GROUP BY keyword
            ORDER BY cnt DESC
        """)
        fig = px.bar(kw_df, x='cnt', y='keyword', orientation='h',
                     color='cnt', color_continuous_scale='Blues', text_auto=True)
        fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)',
                          paper_bgcolor='rgba(0,0,0,0)', font_color='#ccc',
                          xaxis_title='Searches', yaxis_title='',
                          yaxis=dict(autorange='reversed'),
                          coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<div class="section-header">📱 Platform Distribution</div>', unsafe_allow_html=True)
        plat_df = query("""
            SELECT platform, COUNT(*) AS cnt
            FROM fact_search
            WHERE platform IS NOT NULL
            GROUP BY platform
        """)
        fig = px.pie(plat_df, names='platform', values='cnt', hole=0.4,
                     color_discrete_sequence=px.colors.qualitative.Bold)
        fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', font_color='#ccc',
                          legend=dict(orientation='h', y=-0.2))
        st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="section-header">📅 Daily Search Trend</div>', unsafe_allow_html=True)
    daily_search = query("""
        SELECT search_date, COUNT(*) AS searches
        FROM fact_search
        WHERE search_date IS NOT NULL
        GROUP BY search_date
        ORDER BY search_date
    """)
    fig = px.line(daily_search, x='search_date', y='searches',
                  color_discrete_sequence=['#f7944f'])
    fig.update_traces(fill='tozeroy', fillcolor='rgba(247,148,79,0.1)')
    fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                      font_color='#ccc', xaxis_title='', yaxis_title='Searches')
    st.plotly_chart(fig, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 5 — CONTENT ANALYTICS
# ═══════════════════════════════════════════════════════════════════════════════
with tab5:
    st.title("📺 Content Analytics")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="section-header">🏆 Top 10 Users by Total Duration</div>', unsafe_allow_html=True)
        top_users = query("""
            SELECT TOP 10 user_id,
                ISNULL(total_giai_tri,0)+ISNULL(total_phim_truyen,0)+
                ISNULL(total_the_thao,0)+ISNULL(total_thieu_nhi,0)+
                ISNULL(total_truyen_hinh,0) AS total_duration
            FROM customer_profile
            ORDER BY total_duration DESC
        """)
        fig = px.bar(top_users, x='user_id', y='total_duration',
                     color='total_duration', color_continuous_scale='Viridis', text_auto='.2s')
        fig.update_layout(showlegend=False, plot_bgcolor='rgba(0,0,0,0)',
                          paper_bgcolor='rgba(0,0,0,0)', font_color='#ccc',
                          xaxis_title='', yaxis_title='Duration (min)',
                          coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<div class="section-header">📊 Most Watch Day Distribution</div>', unsafe_allow_html=True)
        mwd_df = query("""
            SELECT most_watch_day, COUNT(*) AS cnt
            FROM fact_view
            WHERE most_watch_day IS NOT NULL
            GROUP BY most_watch_day
        """)
        fig = px.pie(mwd_df, names='most_watch_day', values='cnt', hole=0.4,
                     color_discrete_sequence=px.colors.qualitative.Pastel)
        fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', font_color='#ccc',
                          legend=dict(orientation='h', y=-0.2))
        st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="section-header">📈 Daily Category Duration Trend</div>', unsafe_allow_html=True)
    trend_df = query("""
        SELECT view_date,
            SUM(ISNULL(dur_giai_tri,0))    AS [Giai Tri],
            SUM(ISNULL(dur_phim_truyen,0)) AS [Phim Truyen],
            SUM(ISNULL(dur_the_thao,0))    AS [The Thao],
            SUM(ISNULL(dur_thieu_nhi,0))   AS [Thieu Nhi],
            SUM(ISNULL(dur_truyen_hinh,0)) AS [Truyen Hinh]
        FROM fact_view
        GROUP BY view_date
        ORDER BY view_date
    """)
    trend_melted = trend_df.melt(id_vars='view_date', var_name='Category', value_name='Duration')
    fig = px.line(trend_melted, x='view_date', y='Duration', color='Category',
                  color_discrete_sequence=px.colors.qualitative.Bold)
    fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                      font_color='#ccc', xaxis_title='', yaxis_title='Duration (min)')
    st.plotly_chart(fig, use_container_width=True)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 6 — POWER BI
# ═══════════════════════════════════════════════════════════════════════════════
with tab6:
    st.title("📈 Power BI Dashboard")
    st.markdown("Dashboard nhúng từ **Power BI Service** — kết nối trực tiếp `streampulse_dw`")
    st.markdown("---")
    components.iframe(POWERBI_URL, height=600, scrolling=True)
    st.markdown(f"""
    <small style='color:#666'>
    🔗 <a href="{POWERBI_URL}" target="_blank" style='color:#4f8ef7'>
    Mở full screen trong Power BI</a>
    </small>
    """, unsafe_allow_html=True)


# cd "/mnt/d/1. Big Data/Portfolio_Project_BigData/StreamPulse Analytics/app"
# streamlit run app.py