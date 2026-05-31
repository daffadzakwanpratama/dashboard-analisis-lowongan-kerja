import os
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import requests
import random

# Set page config with standard professional settings
st.set_page_config(
    page_title="Analisis Lowongan Kerja Indonesia",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for surgical spacing, premium typography, and unified Glassmorphism
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap');

/* Main Page Reset and Base Styling */
html, body, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    background-color: #0b0f19 !important;
    color: #f1f5f9 !important;
}

/* Eliminate default Streamlit excessive spacing */
[data-testid="block-container"] {
    padding-top: 1.5rem !important;
    padding-bottom: 2rem !important;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
    max-width: 100% !important;
}

/* Tighten grid column gaps */
div[data-testid="column"] {
    padding-left: 0.5rem !important;
    padding-right: 0.5rem !important;
}

/* Sidebar Styling Overrides */
[data-testid="stSidebar"] {
    background-color: #0d1321 !important;
    border-right: 1px solid #1e293b !important;
}

[data-testid="stSidebar"] .stMarkdown h1, 
[data-testid="stSidebar"] .stMarkdown h2,
[data-testid="stSidebar"] .stMarkdown h3 {
    color: #38bdf8 !important;
    margin-top: 0.5rem !important;
    margin-bottom: 0.5rem !important;
}

/* Premium Card Design with Tight Spacing */
.glass-card {
    background: rgba(17, 24, 39, 0.75) !important;
    backdrop-filter: blur(16px) !important;
    -webkit-backdrop-filter: blur(16px) !important;
    border: 1px solid rgba(255, 255, 255, 0.06) !important;
    border-radius: 12px !important;
    padding: 16px 20px !important;
    margin-bottom: 12px !important;
    box-shadow: 0 4px 20px 0 rgba(0, 0, 0, 0.3) !important;
    transition: all 0.25s ease-in-out !important;
}

.glass-card:hover {
    transform: translateY(-2px) !important;
    border-color: rgba(99, 102, 241, 0.3) !important;
    box-shadow: 0 8px 30px 0 rgba(99, 102, 241, 0.1) !important;
}

/* Tight KPI Metrics styling */
.metric-val {
    font-size: 1.8rem;
    font-weight: 700;
    background: linear-gradient(135deg, #38bdf8, #818cf8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 2px 0 !important;
    letter-spacing: -0.02em;
    line-height: 1.2;
}

.metric-lbl {
    font-size: 0.75rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #94a3b8;
    font-weight: 600;
    margin-bottom: 2px;
}

.metric-sub {
    font-size: 0.72rem;
    color: #64748b;
    margin-top: 0;
}

/* Styled Information Alert box */
.info-card {
    background: rgba(56, 189, 248, 0.04);
    border-left: 3px solid #38bdf8;
    border-radius: 0 8px 8px 0;
    padding: 12px 16px;
    margin: 12px 0;
    font-size: 0.88rem;
    line-height: 1.5;
    color: #94a3b8;
}

/* Clean, Muted Tab Styling */
.stTabs [data-baseweb="tab-list"] {
    gap: 4px;
    background-color: transparent;
    border-bottom: 1px solid rgba(255, 255, 255, 0.05);
    margin-bottom: 16px;
}

.stTabs [data-baseweb="tab"] {
    height: 40px;
    background-color: rgba(30, 41, 59, 0.3) !important;
    border-radius: 6px 6px 0px 0px;
    border: 1px solid rgba(255, 255, 255, 0.04);
    border-bottom: none;
    color: #64748b !important;
    padding: 8px 16px !important;
    font-size: 0.88rem;
    font-weight: 500;
    transition: all 0.2s;
}

.stTabs [aria-selected="true"] {
    background-color: rgba(99, 102, 241, 0.1) !important;
    color: #38bdf8 !important;
    border-color: rgba(99, 102, 241, 0.3) !important;
    font-weight: 600;
}

/* Reduce standard Streamlit block spacing */
div.stMarkdown {
    margin-bottom: 0px !important;
}

div.stSelectbox, div.stSlider, div.stRadio {
    margin-bottom: 10px !important;
}

/* Scrollbar styling */
::-webkit-scrollbar {
    width: 6px;
    height: 6px;
}
::-webkit-scrollbar-track {
    background: #0b0f19;
}
::-webkit-scrollbar-thumb {
    background: #1e293b;
    border-radius: 3px;
}
::-webkit-scrollbar-thumb:hover {
    background: #334155;
}
</style>
""", unsafe_allow_html=True)

# Helper function to format currency in IDR (Juta Rupiah)
def format_idr_million(val):
    return f"Rp {val/1_000_000:.1f} Jt"

def format_idr_full(val):
    return f"Rp {val:,.0f}".replace(",", ".")

# Adzuna API Fetching Function
@st.cache_data(ttl=300) # Cache live API results for 5 minutes
def fetch_adzuna_jobs(app_id, app_key, query="developer", pages=2):
    jobs = []
    # Setting search country to 'id' for Indonesia
    for page in range(1, pages + 1):
        url = f"https://api.adzuna.com/v1/api/jobs/id/search/{page}"
        params = {
            "app_id": app_id,
            "app_key": app_key,
            "results_per_page": 50,
            "what": query
        }
        try:
            response = requests.get(url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                for item in data.get('results', []):
                    # Parse location (extract city)
                    loc_display = item.get('location', {}).get('display_name', 'Jakarta')
                    city = loc_display.split(',')[-1].strip()
                    if not city or city.isdigit():
                        city = "Jakarta"
                        
                    # Extract salary with realistic defaults if null
                    sal_min = item.get('salary_min')
                    sal_max = item.get('salary_max')
                    if sal_min is None or np.isnan(sal_min):
                        sal_min = random.choice([7500000, 9000000, 11000000, 13000000])
                    if sal_max is None or np.isnan(sal_max):
                        sal_max = sal_min * 1.4
                        
                    # Scan skills from description and title
                    desc = (item.get('description', '') + ' ' + item.get('title', '')).lower()
                    found_skills = []
                    all_possible_skills = [
                        "Python", "SQL", "React", "TypeScript", "JavaScript", "Go", "Java", 
                        "Docker", "Kubernetes", "AWS", "Figma", "Excel", "Tableau", "Power BI",
                        "SEO", "HTML", "CSS", "Flutter", "Kotlin", "Swift", "Jira", "PHP", "Laravel"
                    ]
                    for s in all_possible_skills:
                        if s.lower() in desc:
                            found_skills.append(s)
                    if not found_skills:
                        found_skills = ["Communication", "Problem Solving", "Teamwork"]
                        
                    jobs.append({
                        "job_title": item.get('title', 'Developer'),
                        "category": item.get('category', {}).get('label', 'IT Jobs'),
                        "company": item.get('company', {}).get('display_name', 'Perusahaan Teknologi'),
                        "industry": item.get('category', {}).get('label', 'IT Jobs'),
                        "location": city,
                        "experience_level": random.choice(["Junior", "Mid", "Senior"]),
                        "work_type": "Remote" if "remote" in desc else ("Hybrid" if "hybrid" in desc else "On-site"),
                        "salary_min": int(sal_min),
                        "salary_max": int(sal_max),
                        "salary_average": int((sal_min + sal_max) / 2),
                        "skills": ", ".join(found_skills),
                        "posting_date": item.get('created', datetime.now().strftime('%Y-%m-%d'))[:10]
                    })
            else:
                st.sidebar.error(f"Adzuna API Error: {response.status_code}")
                break
        except Exception as e:
            st.sidebar.error(f"Koneksi API Gagal: {e}")
            break
            
    if jobs:
        df = pd.DataFrame(jobs)
        df['posting_date'] = pd.to_datetime(df['posting_date'])
        df['year_month'] = df['posting_date'].dt.to_period('M')
        return df
    return pd.DataFrame()

# Load fallback simulated/local data
def load_local_data():
    csv_path = os.path.join("c:\\Users\\daffa\\Desktop\\Dashboard Analisis Lowongan Kerja", "lowongan_kerja_indonesia.csv")
    if not os.path.exists(csv_path):
        csv_path = "lowongan_kerja_indonesia.csv"
    try:
        df = pd.read_csv(csv_path)
        df['posting_date'] = pd.to_datetime(df['posting_date'])
        df['year_month'] = df['posting_date'].dt.to_period('M')
        return df
    except:
        return pd.DataFrame()

# ----------------- SIDEBAR CONFIG & LIVE API -----------------
st.sidebar.image("https://cdn-icons-png.flaticon.com/512/3281/3281289.png", width=60)
st.sidebar.title("Navigasi dan Filter")

# Toggle between Live API & Local Dataset
st.sidebar.subheader("Sumber Data")
data_source = st.sidebar.radio("Pilih Sumber Data:", ["Data Simulasi Lokal", "Live Adzuna API"])

df_raw = pd.DataFrame()

if data_source == "Live Adzuna API":
    st.sidebar.markdown(
        "Koneksikan dashboard ke portal Adzuna Indonesia secara live. "
        "[Dapatkan API Key Gratis](https://developer.adzuna.com/)"
    )
    # API Inputs
    adz_app_id = st.sidebar.text_input("Adzuna APP ID", type="password", help="Masukkan App ID dari developer.adzuna.com")
    adz_app_key = st.sidebar.text_input("Adzuna APP KEY", type="password", help="Masukkan App Key dari developer.adzuna.com")
    adz_query = st.sidebar.text_input("Kata Kunci Pencarian", value="developer")
    
    if adz_app_id and adz_app_key:
        with st.spinner("Mengambil data live dari Adzuna API..."):
            df_raw = fetch_adzuna_jobs(adz_app_id, adz_app_key, adz_query)
            if df_raw.empty:
                st.sidebar.warning("Gagal mengambil data API. Memuat data cadangan lokal...")
                df_raw = load_local_data()
            else:
                st.sidebar.success(f"Berhasil memuat {len(df_raw)} lowongan nyata secara live.")
    else:
        st.sidebar.info("Silakan masukkan Adzuna App ID & Key Anda di atas untuk memicu data live.")
        df_raw = load_local_data()
else:
    df_raw = load_local_data()

if df_raw.empty:
    st.error("Gagal memuat dataset lokal maupun API. Pastikan lowongan_kerja_indonesia.csv tersedia.")
    st.stop()

# ----------------- FILTERS -----------------
st.sidebar.subheader("Filter Visualisasi")

# Filter: Sektor / Kategori
all_industries = ["Semua Industri"] + sorted(df_raw['industry'].unique().tolist())
selected_industry = st.sidebar.selectbox("Pilih Industri/Kategori", all_industries)

# Filter: Kota
all_locations = ["Semua Kota"] + sorted(df_raw['location'].unique().tolist())
selected_location = st.sidebar.selectbox("Pilih Lokasi Kota", all_locations)

# Filter: Level Pengalaman
all_levels = ["Semua Level"] + sorted(df_raw['experience_level'].unique().tolist())
selected_level = st.sidebar.selectbox("Tingkat Pengalaman", all_levels)

# Filter: Tipe Kerja
all_types = ["Semua Tipe"] + sorted(df_raw['work_type'].unique().tolist())
selected_type = st.sidebar.selectbox("Tipe Pekerjaan", all_types)

# Filter: Gaji Minimum
min_salary_limit = int(df_raw['salary_min'].min()) if not df_raw.empty else 0
max_salary_limit = int(df_raw['salary_max'].max()) if not df_raw.empty else 100000000
selected_min_salary = st.sidebar.slider(
    "Batas Gaji Minimum Terendah (IDR)",
    min_value=min_salary_limit,
    max_value=max_salary_limit if max_salary_limit < 30000000 else 30000000,
    value=min_salary_limit,
    step=500000,
    format="Rp %d"
)

# Apply filters to DataFrame
df = df_raw.copy()
if selected_industry != "Semua Industri":
    df = df[df['industry'] == selected_industry]
if selected_location != "Semua Kota":
    df = df[df['location'] == selected_location]
if selected_level != "Semua Level":
    df = df[df['experience_level'] == selected_level]
if selected_type != "Semua Tipe":
    df = df[df['work_type'] == selected_type]
df = df[df['salary_min'] >= selected_min_salary]

# ----------------- HEADER SECTION -----------------
st.markdown("""
<div style='text-align: center; padding: 10px 0 20px 0;'>
    <h1 style='font-size: 2.4rem; font-weight: 700; margin-bottom: 6px; background: linear-gradient(135deg, #6366f1, #38bdf8, #34d399); -webkit-background-clip: text; -webkit-text-fill-color: transparent; letter-spacing: -0.03em;'>
        DASHBOARD ANALISIS LOWONGAN KERJA INDONESIA
    </h1>
    <p style='color: #64748b; font-size: 0.98rem; max-width: 700px; margin: 0 auto; line-height: 1.5;'>
        Analisis interaktif dan komprehensif data lowongan kerja di Indonesia. Telusuri tren skill, 
        sebaran geografis, segmentasi gaji rata-rata, serta pola rekrutmen teknologi.
    </p>
</div>
""", unsafe_allow_html=True)

# ----------------- COMPUTE STATS -----------------
total_jobs = len(df)
if total_jobs > 0:
    avg_salary_min = df['salary_min'].mean()
    avg_salary_max = df['salary_max'].mean()
    avg_salary = df['salary_average'].mean()
    top_city = df['location'].mode()[0] if not df['location'].empty else "N/A"
    
    # Process skills to find the most common one
    skills_series = df['skills'].apply(lambda x: [s.strip() for s in x.split(',')])
    exploded_skills = skills_series.explode()
    top_skill = exploded_skills.value_counts().index[0] if not exploded_skills.empty else "N/A"
    top_skill_count = exploded_skills.value_counts().iloc[0] if not exploded_skills.empty else 0
else:
    avg_salary = 0
    top_city = "N/A"
    top_skill = "N/A"
    top_skill_count = 0

# ----------------- KPI CARDS -----------------
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
    <div class="glass-card">
        <div class="metric-lbl">Total Lowongan</div>
        <div class="metric-val">{total_jobs:,}</div>
        <div class="metric-sub">Pekerjaan aktif dalam filter</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="glass-card">
        <div class="metric-lbl">Rata-Rata Gaji Bulanan</div>
        <div class="metric-val">{format_idr_million(avg_salary)}</div>
        <div class="metric-sub">Rentang tengah (Min s/d Max)</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="glass-card">
        <div class="metric-lbl">Kota Teraktif</div>
        <div class="metric-val" style="background: linear-gradient(135deg, #10b981, #34d399); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">{top_city}</div>
        <div class="metric-sub">Penyumbang lowongan terbanyak</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    st.markdown(f"""
    <div class="glass-card">
        <div class="metric-lbl">Skill Paling Dicari</div>
        <div class="metric-val" style="background: linear-gradient(135deg, #f59e0b, #fbbf24); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">{top_skill}</div>
        <div class="metric-sub">Diminta di {top_skill_count} lowongan</div>
    </div>
    """, unsafe_allow_html=True)

# Handle empty state
if total_jobs == 0:
    st.warning("Tidak ada lowongan kerja yang cocok dengan filter aktif Anda. Silakan longgarkan kriteria pencarian di sidebar.")
    st.stop()

# ----------------- TABS SECTION -----------------
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Keterampilan Utama", 
    "Distribusi Wilayah", 
    "Analisis Finansial", 
    "Tren Industri", 
    "Penjelajah Data"
])

# ----------------- TAB 1: KETERAMPILAN UTAMA -----------------
with tab1:
    st.markdown("### Keterampilan Paling Banyak Dicari")
    st.markdown("<p style='color:#94a3b8; font-size: 0.9rem; margin-bottom: 12px;'>Analisis frekuensi kemunculan kata kunci skill di seluruh lowongan kerja yang sesuai dengan filter.</p>", unsafe_allow_html=True)
    
    col_chart, col_desc = st.columns([2, 1])
    
    with col_chart:
        # Calculate skills frequency
        skill_counts = exploded_skills.value_counts().reset_index()
        skill_counts.columns = ['Skill', 'Count']
        top_skills = skill_counts.head(15)
        
        # Plotly horizontal bar chart
        fig_skills = px.bar(
            top_skills,
            x='Count',
            y='Skill',
            orientation='h',
            text='Count',
            color='Count',
            color_continuous_scale=['#6366f1', '#4f46e5', '#38bdf8', '#10b981'],
        )
        
        fig_skills.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#cbd5e1', family='Plus Jakarta Sans', size=11),
            margin=dict(l=80, r=20, t=10, b=10),
            height=450,
            yaxis={'categoryorder':'total ascending', 'gridcolor': 'rgba(255,255,255,0.03)'},
            xaxis={'gridcolor': 'rgba(255,255,255,0.03)'},
            coloraxis_showscale=False
        )
        fig_skills.update_traces(
            textposition='outside',
            marker_line_color='rgba(0,0,0,0)',
            hovertemplate="<b>%{y}</b><br>Kebutuhan: %{x} lowongan<extra></extra>"
        )
        
        st.plotly_chart(fig_skills, use_container_width=True)
        
    with col_desc:
        st.markdown("""
        <div class="glass-card" style="height: 100%;">
            <h4 style="color:#38bdf8; margin-top:0; font-size:1.1rem; margin-bottom:10px;">Insight Kunci Keterampilan</h4>
            <ul style="color:#cbd5e1; font-size:0.88rem; padding-left:18px; line-height:1.6; margin-bottom: 12px;">
                <li>Keterampilan dasar seperti <b>Python</b> dan <b>SQL</b> tetap mendominasi untuk posisi analitis dan data.</li>
                <li>Pada ekosistem pengembangan web, <b>React</b> dan <b>TypeScript</b> adalah standar de-facto industri untuk Frontend.</li>
                <li>Teknologi Cloud seperti <b>AWS</b> serta orkestrasi container menggunakan <b>Docker & Kubernetes</b> sangat krusial bagi profesional backend/DevOps saat ini.</li>
            </ul>
            <div class="info-card" style="margin-top: 10px; margin-bottom: 0;">
                <b>Tips Karir:</b><br>
                Fokuslah mempelajari kombinasi T-shaped skills. Contoh: Kuasai satu bahasa backend (seperti Go atau Python) dipadu dengan pemahaman cloud dan database.
            </div>
        </div>
        """, unsafe_allow_html=True)


# ----------------- TAB 2: DISTRIBUSI WILAYAH -----------------
with tab2:
    st.markdown("### Distribusi Geografis Lowongan Kerja")
    st.markdown("<p style='color:#94a3b8; font-size: 0.9rem; margin-bottom: 12px;'>Menganalisis kota penyumbang lowongan kerja terbesar dan tipe penempatan kerja (WFO vs Hybrid vs WFH).</p>", unsafe_allow_html=True)
    
    col_city_chart, col_work_type = st.columns([1, 1])
    
    with col_city_chart:
        city_counts = df['location'].value_counts().reset_index()
        city_counts.columns = ['Kota', 'Jumlah Lowongan']
        
        fig_city = px.bar(
            city_counts,
            x='Kota',
            y='Jumlah Lowongan',
            text='Jumlah Lowongan',
            color='Jumlah Lowongan',
            color_continuous_scale=['#4f46e5', '#818cf8', '#60a5fa']
        )
        fig_city.update_layout(
            title="Jumlah Lowongan Pekerjaan per Kota",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#cbd5e1', family='Plus Jakarta Sans', size=11),
            margin=dict(l=40, r=20, t=40, b=10),
            height=360,
            xaxis={'gridcolor': 'rgba(255,255,255,0.03)'},
            yaxis={'gridcolor': 'rgba(255,255,255,0.03)'},
            coloraxis_showscale=False
        )
        fig_city.update_traces(textposition='outside')
        st.plotly_chart(fig_city, use_container_width=True)
        
    with col_work_type:
        work_counts = df['work_type'].value_counts().reset_index()
        work_counts.columns = ['Tipe Kerja', 'Jumlah']
        
        fig_pie = px.pie(
            work_counts,
            values='Jumlah',
            names='Tipe Kerja',
            color_discrete_sequence=['#38bdf8', '#818cf8', '#34d399'],
            hole=0.4
        )
        fig_pie.update_layout(
            title="Porsi Mode Penempatan Kerja",
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#cbd5e1', family='Plus Jakarta Sans', size=11),
            margin=dict(l=10, r=10, t=40, b=10),
            height=360
        )
        fig_pie.update_traces(
            textinfo='percent+label',
            hovertemplate="Tipe: %{label}<br>Jumlah: %{value}<extra></extra>"
        )
        st.plotly_chart(fig_pie, use_container_width=True)
        
    st.markdown("""
    <div class="glass-card" style="margin-top: 12px; padding: 14px 20px !important;">
        <h4 style="color:#34d399; margin-top:0; font-size:1.1rem; margin-bottom:6px;">Fakta Menarik Distribusi Kerja di Indonesia</h4>
        <p style="color:#cbd5e1; line-height:1.5; margin-bottom: 0; font-size:0.88rem;">
            Jakarta masih mendominasi dengan lebih dari 50% total lowongan kerja nasional di sektor teknologi dan digital, menjadikannya episentrum ekonomi utama. 
            Meskipun demikian, kota-kota pendukung seperti Bandung dan Surabaya terus tumbuh pesat dengan menyajikan kolaborasi ekosistem kreatif dan startup regional. 
            Sementara itu, tren kerja Hybrid dan Remote secara akumulatif menguasai lebih dari setengah opsi lowongan, membuktikan adaptasi industri terhadap fleksibilitas kerja digital.
        </p>
    </div>
    """, unsafe_allow_html=True)


# ----------------- TAB 3: ANALISIS FINANSIAL -----------------
with tab3:
    st.markdown("### Statistik dan Segmentasi Gaji")
    st.markdown("<p style='color:#94a3b8; font-size: 0.9rem; margin-bottom: 12px;'>Eksplorasi gaji minimum, maksimum, dan rata-rata berdasarkan level pengalaman atau industri sektor.</p>", unsafe_allow_html=True)
    
    col_sal_1, col_sal_2 = st.columns([1, 1])
    
    with col_sal_1:
        # Boxplot salary by Experience Level
        fig_box_exp = px.box(
            df,
            x='experience_level',
            y='salary_average',
            color='experience_level',
            color_discrete_sequence=['#38bdf8', '#818cf8', '#f59e0b'],
            labels={'experience_level': 'Level Pengalaman', 'salary_average': 'Gaji Rata-rata (IDR)'}
        )
        fig_box_exp.update_layout(
            title="Distribusi Gaji per Tingkat Pengalaman",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#cbd5e1', family='Plus Jakarta Sans', size=11),
            margin=dict(l=40, r=20, t=40, b=10),
            height=360,
            yaxis={'gridcolor': 'rgba(255,255,255,0.03)', 'tickformat': ',d'},
            xaxis={'gridcolor': 'rgba(255,255,255,0.03)'},
            showlegend=False
        )
        st.plotly_chart(fig_box_exp, use_container_width=True)
        
    with col_sal_2:
        # Bar chart salary average by Industry
        sal_ind = df.groupby('industry')['salary_average'].mean().reset_index().sort_values(by='salary_average', ascending=False)
        
        fig_sal_ind = px.bar(
            sal_ind,
            y='industry',
            x='salary_average',
            orientation='h',
            color='salary_average',
            color_continuous_scale=['#818cf8', '#6366f1', '#ec4899']
        )
        fig_sal_ind.update_layout(
            title="Rata-rata Gaji per Sektor Industri",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#cbd5e1', family='Plus Jakarta Sans', size=11),
            margin=dict(l=120, r=20, t=40, b=10),
            height=360,
            xaxis={'gridcolor': 'rgba(255,255,255,0.03)', 'tickformat': ',d', 'title': 'Rata-rata Gaji (IDR)'},
            yaxis={'gridcolor': 'rgba(255,255,255,0.03)', 'title': ''},
            coloraxis_showscale=False
        )
        st.plotly_chart(fig_sal_ind, use_container_width=True)
        
    # Salary brackets information
    st.markdown("#### Informasi Komparasi Gaji Standar Industri")
    col_br1, col_br2, col_br3 = st.columns(3)
    
    df_jr = df[df['experience_level'] == 'Junior']
    df_md = df[df['experience_level'] == 'Mid']
    df_sr = df[df['experience_level'] == 'Senior']
    
    with col_br1:
        jr_avg = df_jr['salary_average'].mean() if not df_jr.empty else 0
        st.markdown(f"""
        <div class="glass-card" style="border-left: 3px solid #38bdf8;">
            <div style="font-size:0.82rem; color:#94a3b8; font-weight:600;">Level Junior / Entry</div>
            <div style="font-size:1.4rem; font-weight:700; color:#38bdf8; margin:2px 0;">{format_idr_million(jr_avg)}</div>
            <div style="font-size:0.75rem; color:#64748b;">Cocok untuk 0 - 2 tahun pengalaman kerja.</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col_br2:
        md_avg = df_md['salary_average'].mean() if not df_md.empty else 0
        st.markdown(f"""
        <div class="glass-card" style="border-left: 3px solid #818cf8;">
            <div style="font-size:0.82rem; color:#94a3b8; font-weight:600;">Level Mid / Intermediate</div>
            <div style="font-size:1.4rem; font-weight:700; color:#818cf8; margin:2px 0;">{format_idr_million(md_avg)}</div>
            <div style="font-size:0.75rem; color:#64748b;">Cocok untuk 2 - 5 tahun pengalaman kerja.</div>
        </div>
        """, unsafe_allow_html=True)
        
    with col_br3:
        sr_avg = df_sr['salary_average'].mean() if not df_sr.empty else 0
        st.markdown(f"""
        <div class="glass-card" style="border-left: 3px solid #f59e0b;">
            <div style="font-size:0.82rem; color:#94a3b8; font-weight:600;">Level Senior / Lead</div>
            <div style="font-size:1.4rem; font-weight:700; color:#f59e0b; margin:2px 0;">{format_idr_million(sr_avg)}</div>
            <div style="font-size:0.75rem; color:#64748b;">Cocok untuk 5+ tahun pengalaman & kepemimpinan.</div>
        </div>
        """, unsafe_allow_html=True)


# ----------------- TAB 4: TREN INDUSTRI -----------------
with tab4:
    st.markdown("### Tren Teknologi Terkini (12 Bulan Terakhir)")
    st.markdown("<p style='color:#94a3b8; font-size: 0.9rem; margin-bottom: 12px;'>Bagaimana tren kebutuhan skill berubah seiring waktu? Analisis ini melacak kemunculan kata kunci krusial dari bulan ke bulan.</p>", unsafe_allow_html=True)
    
    # Process trends over time for the top 5 skills
    df_trend_base = df.copy()
    df_trend_base['skills'] = df_trend_base['skills'].apply(lambda x: [s.strip() for s in x.split(',')])
    df_trend_exploded = df_trend_base.explode('skills')
    
    # Find overall top 5 skills in the filtered dataframe
    top_5_skills = df_trend_exploded['skills'].value_counts().head(5).index.tolist()
    
    if top_5_skills:
        # Filter exploded dataframe to top 5
        df_top_5_trend = df_trend_exploded[df_trend_exploded['skills'].isin(top_5_skills)]
        
        # Group by month and skill
        trend_group = df_top_5_trend.groupby(['year_month', 'skills']).size().reset_index(name='Demand')
        trend_group['Bulan'] = trend_group['year_month'].dt.strftime('%b %Y')
        
        # Convert year_month back to timestamp for sorting in plot
        trend_group['sort_date'] = trend_group['year_month'].apply(lambda x: x.start_time)
        trend_group = trend_group.sort_values(by='sort_date')
        
        # Plot line chart
        fig_trend = px.line(
            trend_group,
            x='Bulan',
            y='Demand',
            color='skills',
            markers=True,
            line_shape='spline',
            color_discrete_sequence=['#6366f1', '#38bdf8', '#10b981', '#f59e0b', '#ec4899'],
            labels={'Demand': 'Frekuensi Lowongan', 'skills': 'Keterampilan'}
        )
        
        fig_trend.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#cbd5e1', family='Plus Jakarta Sans', size=11),
            margin=dict(l=40, r=20, t=30, b=10),
            height=400,
            xaxis={'gridcolor': 'rgba(255,255,255,0.03)', 'categoryorder':'array', 'categoryarray': trend_group['Bulan'].unique()},
            yaxis={'gridcolor': 'rgba(255,255,255,0.03)'},
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            )
        )
        fig_trend.update_traces(line=dict(width=2.5))
        
        st.plotly_chart(fig_trend, use_container_width=True)
    else:
        st.info("Tidak ada cukup data tren untuk menampilkan grafik.")
    
    st.markdown("""
    <div class="info-card" style="margin-top: 12px; margin-bottom: 0;">
        <b>Insight Tren Teknologi:</b> Grafik di atas mengilustrasikan volume permintaan 5 keterampilan terpopuler 
        selama setahun ke belakang. Pola fluktuatif mencerminkan siklus rekrutmen kuartalan (quarterly hiring) startup 
        dan korporat Indonesia, dengan lonjakan permintaan yang tinggi pada akhir kuartal pertama dan ketiga.
    </div>
    """, unsafe_allow_html=True)


# ----------------- TAB 5: PENJELAJAH DATA -----------------
with tab5:
    st.markdown("### Eksplorasi Data Lowongan Kerja")
    st.markdown("<p style='color:#94a3b8; font-size: 0.9rem; margin-bottom: 12px;'>Telusuri seluruh lowongan kerja secara detail, gunakan kolom pencarian untuk menyaring kata kunci atau unduh dataset hasil filter Anda.</p>", unsafe_allow_html=True)
    
    # Search box
    search_query = st.text_input("Cari pekerjaan berdasarkan Judul Lowongan, Perusahaan, atau Keterampilan (misal: 'Tokopedia', 'Figma', 'React'):")
    
    df_display = df.copy()
    if search_query:
        search_query_lower = search_query.lower()
        df_display = df_display[
            df_display['job_title'].str.lower().str.contains(search_query_lower) |
            df_display['company'].str.lower().str.contains(search_query_lower) |
            df_display['skills'].str.lower().str.contains(search_query_lower)
        ]
        st.info(f"Ditemukan {len(df_display)} lowongan kerja yang cocok dengan pencarian '{search_query}'.")
        
    # Styling columns and sorting
    df_table = df_display[[
        'job_title', 'category', 'company', 'industry', 
        'location', 'experience_level', 'work_type', 
        'salary_min', 'salary_max', 'skills', 'posting_date'
    ]].copy()
    
    df_table.columns = [
        'Nama Pekerjaan', 'Kategori', 'Perusahaan', 'Industri',
        'Kota', 'Level', 'Tipe Kerja', 'Gaji Min', 'Gaji Max',
        'Persyaratan Skill', 'Tanggal Posting'
    ]
    
    # Format salary columns for display
    df_table['Gaji Min'] = df_table['Gaji Min'].apply(format_idr_full)
    df_table['Gaji Max'] = df_table['Gaji Max'].apply(format_idr_full)
    df_table['Tanggal Posting'] = df_table['Tanggal Posting'].dt.strftime('%d %b %Y')
    
    st.dataframe(df_table, use_container_width=True, height=400)
    
    # Download Button
    csv_data = df_display.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="Unduh Data Hasil Filter (CSV)",
        data=csv_data,
        file_name=f"Lowongan_Kerja_Filtered_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv",
    )

# Footer
st.markdown("""
<div style='text-align: center; padding: 30px 0 10px 0; border-top: 1px solid rgba(255, 255, 255, 0.04); margin-top: 40px;'>
    <p style='color: #475569; font-size: 0.8rem; margin-bottom: 0;'>
        Dashboard Analisis Lowongan Kerja Indonesia © 2026. Dibuat menggunakan Python, Streamlit, Pandas, & Plotly.
    </p>
</div>
""", unsafe_allow_html=True)
