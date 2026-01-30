import streamlit as st
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
from pathlib import Path

# ================== 1) Page ==================
st.set_page_config(
    page_title="TERANGA AIRWAYS — Satisfaction",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============ 1.b) Toggle de thème ============
# Valeur par défaut = Dark
if "dark_mode" not in st.session_state:
    st.session_state["dark_mode"] = True

st.session_state["dark_mode"] = st.sidebar.toggle("Mode sombre", value=st.session_state["dark_mode"])
DARK = st.session_state["dark_mode"]

# ================== 2) Palette & Styles ==================
if DARK:
    # --- DARK ---
    COLOR_OK  = "#22c55e"   # Vert OK
    COLOR_KO  = "#f87171"   # Rouge KO doux
    PRIMARY   = "#60a5fa"   # Bleu accent
    MUTED     = "#94a3b8"   # Gris secondaire
    BG_SOFT   = "#0b1220"   # Fond principal (bleu nuit)
    PANEL_BG  = "#0f172a"   # Panneaux / figures
    TEXT_COL  = "#e5e7eb"   # Texte clair
    CARD_BG   = "rgba(15, 23, 42, 0.55)"  # “glass” sombre
    seaborn_style = "darkgrid"
    plt_style = "dark_background"
else:
    # --- LIGHT ---
    COLOR_OK  = "#22c55e"
    COLOR_KO  = "#ef4444"
    PRIMARY   = "#1f6feb"
    MUTED     = "#64748b"
    BG_SOFT   = "#f8fafc"
    PANEL_BG  = "#ffffff"
    TEXT_COL  = "#0f172a"
    CARD_BG   = "rgba(255,255,255,0.65)"
    seaborn_style = "whitegrid"
    plt_style = "default"

sns.set_theme(style=seaborn_style)
try:
    plt.style.use(plt_style)
except Exception:
    pass

plt.rcParams.update({
    "axes.facecolor": PANEL_BG,
    "figure.facecolor": PANEL_BG,
    "savefig.facecolor": PANEL_BG,
    "axes.edgecolor": "#1f2937" if DARK else "#e5e7eb",
    "grid.color": "#1f2937" if DARK else "#e5e7eb",
    "axes.labelcolor": TEXT_COL,
    "xtick.color": TEXT_COL,
    "ytick.color": TEXT_COL,
    "text.color": TEXT_COL,
    "axes.titlesize": 12,
    "axes.labelsize": 10,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 9,
})

# ----------- CSS global -----------
st.markdown(
    f"""
    <style>
    .stApp {{
        background: linear-gradient(180deg, {"#0b1220" if DARK else "#ffffff"} 0%, {"#0c162c" if DARK else BG_SOFT} 60%, {"#0b1220" if DARK else "#ffffff"} 100%);
        color: {TEXT_COL};
    }}

    .hero {{
        background: linear-gradient(135deg, rgba(96,165,250,0.10) 0%, rgba(34,197,94,0.10) 100%);
        border: 1px solid rgba(148,163,184,0.18);
        border-radius: 16px;
        padding: 18px 22px;
        margin-bottom: 8px;
        box-shadow: 0 8px 24px rgba(2,6,23,0.35);
    }}
    .hero h1 {{
        font-size: 26px !important;
        margin: 0 !important;
        color: {"#f1f5f9" if DARK else "#0f172a"};
        letter-spacing: 0.2px;
    }}
    .hero-sub {{
        color: {MUTED};
        font-size: 14px;
        margin-top: 6px;
    }}

    .kpi-card {{
        background: {CARD_BG};
        border: 1px solid rgba(148,163,184,0.18);
        border-radius: 14px;
        padding: 16px 16px 12px 16px;
        box-shadow: 0 10px 28px rgba(2,6,23,0.35);
        backdrop-filter: blur(8px);
        height: 110px;
    }}
    .kpi-title {{
        color: {MUTED};
        font-size: 12px;
        margin-bottom: 6px;
    }}
    .kpi-value {{
        font-size: 24px;
        font-weight: 700;
        color: {TEXT_COL};
        line-height: 1.1;
    }}
    .kpi-pill {{
        display: inline-block;
        padding: 3px 8px;
        border-radius: 999px;
        font-size: 12px;
        margin-top: 8px;
        background: {"rgba(96,165,250,0.10)" if DARK else "#eef2ff"};
        color: {PRIMARY};
        border: 1px solid {"rgba(96,165,250,0.25)" if DARK else "rgba(31,111,235,0.25)"};
    }}

    button[role="tab"] {{
        border-radius: 999px !important;
        padding: 6px 12px !important;
        margin-right: 6px !important;
        border: 1px solid rgba(148,163,184,0.22) !important;
        background: {"rgba(2,6,23,0.2)" if DARK else "rgba(2,6,23,0.03)"} !important;
        color: {TEXT_COL} !important;
    }}
    button[role="tab"][aria-selected="true"] {{
        background: {"rgba(96,165,250,0.15)" if DARK else "rgba(31,111,235,0.10)"} !important;
        border-color: {"rgba(96,165,250,0.35)" if DARK else "rgba(31,111,235,0.35)"} !important;
    }}

    section[data-testid="stSidebar"] {{
        background-color: {"rgba(2,6,23,0.35)" if DARK else "#ffffff50"};
        backdrop-filter: blur(6px);
        border-right: 1px solid rgba(148,163,184,0.18);
    }}
    .sidebar-title {{
        color: {"#f1f5f9" if DARK else "#0f172a"}; font-weight: 700; margin-bottom: 8px;
    }}
    .reset-btn > button {{
        width: 100%;
        border-radius: 10px;
        border: 1px solid rgba(148,163,184,0.25);
        color: {TEXT_COL};
    }}

    h3, h2 {{
        margin-bottom: 0.2rem !important;
        margin-top: 0.6rem !important;
    }}
    </style>
    """,
    unsafe_allow_html=True
)

# ================== 3) Chargement des données ==================
@st.cache_data(show_spinner=False)
def load_airline() -> pd.DataFrame:
    paths = [
        Path("datasset/airline_passenger_satisfaction.csv"),
        Path("dataset/airline_passenger_satisfaction.csv"),
        Path("airline_passenger_satisfaction.csv"),
    ]
    df = None
    for p in paths:
        if p.exists():
            df = pd.read_csv(p)
            break
    if df is None:
        st.error("Fichier **airline_passenger_satisfaction.csv** introuvable. Place-le dans `datasset/`, `dataset/` ou à la racine.")
        st.stop()

    df.columns = [c.strip() for c in df.columns]
    for c in ["Departure Delay", "Arrival Delay", "Flight Distance", "Age"]:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")

    if "Satisfaction" in df.columns:
        df["Satisfaction"] = df["Satisfaction"].astype(str).str.strip()
        df["Satisfaction"] = pd.Categorical(
            df["Satisfaction"],
            categories=["Neutral or Dissatisfied", "Satisfied"],
            ordered=True
        )
        df["SatisfiedFlag"] = (df["Satisfaction"] == "Satisfied").astype("Int64")
    else:
        df["SatisfiedFlag"] = pd.Series(pd.array([pd.NA]*len(df), dtype="Int64"))

    if "Age" in df.columns:
        df["Age Band"] = pd.cut(
            df["Age"], bins=[0, 18, 25, 35, 45, 60, 120],
            labels=["<18", "18-24", "25-34", "35-44", "45-59", "60+"], right=False
        )

    if {"Departure Delay","Arrival Delay"}.issubset(df.columns):
        df["Delay Max"] = df[["Departure Delay","Arrival Delay"]].max(axis=1)
        df["Delay Group"] = pd.cut(
            df["Delay Max"],
            bins=[-1, 0, 30, 60, 120, 1e9],
            labels=["No delay", "0–30 min", "30–60 min", "60–120 min", "120+ min"]
        )
    return df

airline = load_airline()

# ================== 4) Header (bannière + logo) ==================
left, right = st.columns([2, 6], vertical_alignment="center")
with left:
    logo_candidates = [
        Path("assets/logo_airway_dark.png") if DARK else Path("assets/logo_airway.png"),
        Path("assets/logo_airway@2x.png"),
        Path("assets/logo_airway.png"),
        Path("logo_airway.png"),
    ]
    shown = False
    for p in logo_candidates:
        if p.exists():
            st.image(str(p), width=220)
            shown = True
            break
    if not shown:
        st.caption(" Logo introuvable (ajoute `assets/logo_airway.png` et `assets/logo_airway_dark.png`).")

with right:
    st.markdown(
        """
        <div class="hero">
            <h1> TERANGA AIRWAYS — Satisfaction des passagers</h1>
            <div class="hero-sub">Vue exécutive — filtres interactifs, facteurs clés, segments & opérations</div>
        </div>
        """,
        unsafe_allow_html=True
    )

st.sidebar.markdown('<div class="sidebar-title">🎛️ Filtres</div>', unsafe_allow_html=True)

# ================== 5) Filtres ==================
sat_options    = sorted(airline["Satisfaction"].dropna().unique()) if "Satisfaction" in airline.columns else []
gender_options = sorted(airline["Gender"].dropna().unique()) if "Gender" in airline.columns else []
travel_options = sorted(airline["Type of Travel"].dropna().unique()) if "Type of Travel" in airline.columns else []

selected_satisfaction = st.sidebar.multiselect("Satisfaction", options=sat_options, default=sat_options)
selected_gender       = st.sidebar.multiselect("Genre", options=gender_options, default=gender_options)
selected_travel       = st.sidebar.multiselect("Type de voyage", options=travel_options, default=travel_options)

if "Age" in airline.columns:
    finite_age = airline["Age"].dropna()
    if len(finite_age):
        age_min, age_max = int(np.floor(finite_age.min())), int(np.ceil(finite_age.max()))
        selected_age = st.sidebar.slider("Âge (intervalle)", min_value=age_min, max_value=age_max, value=(age_min, age_max), step=1)
    else:
        selected_age = None
else:
    selected_age = None

with st.sidebar.container():
    st.markdown('<div class="reset-btn">', unsafe_allow_html=True)
    if st.button("↻ Réinitialiser les filtres"):
        st.experimental_rerun()
    st.markdown('</div>', unsafe_allow_html=True)

# ================== 6) Application des filtres ==================
f = airline.copy()
if selected_satisfaction:
    f = f[f["Satisfaction"].isin(selected_satisfaction)]
if selected_gender:
    f = f[f["Gender"].isin(selected_gender)]
if selected_travel:
    f = f[f["Type of Travel"].isin(selected_travel)]
if selected_age and "Age" in f.columns:
    f = f[f["Age"].between(selected_age[0], selected_age[1])]

# ================== 7) KPIs ==================
total   = len(f)
sat_pct = float(f["SatisfiedFlag"].astype(float).mean() * 100) if total else 0.0
avg_dep = f["Departure Delay"].mean() if "Departure Delay" in f.columns and total else np.nan
avg_arr = f["Arrival Delay"].mean() if "Arrival Delay" in f.columns and total else np.nan

k1, k2, k3 = st.columns(3)
with k1:
    st.markdown(f"""
    <div class="kpi-card">
      <div class="kpi-title">👥 Personnes</div>
      <div class="kpi-value">{str(f"{total:,}").replace(",", " ")}</div>
      <span class="kpi-pill">Données filtrées</span>
    </div>
    """, unsafe_allow_html=True)

with k2:
    st.markdown(f"""
    <div class="kpi-card">
      <div class="kpi-title">👍 Taux de satisfaction</div>
      <div class="kpi-value" style="color:{COLOR_OK if sat_pct>=50 else COLOR_KO}">{sat_pct:.1f}%</div>
      <span class="kpi-pill">Objectif: 85%</span>
    </div>
    """, unsafe_allow_html=True)

with k3:
    val = f"{avg_dep:.1f} / {avg_arr:.1f} min" if np.isfinite(avg_dep) and np.isfinite(avg_arr) else "N/A"
    st.markdown(f"""
    <div class="kpi-card">
      <div class="kpi-title">⏱️ Retards moyens D / A</div>
      <div class="kpi-value">{val}</div>
      <span class="kpi-pill">Moindre est meilleur</span>
    </div>
    """, unsafe_allow_html=True)

st.caption("Ces indicateurs reflètent **les personnes correspondant aux filtres** à gauche.")
st.divider()

# ================== 8) Onglets ==================
tab_overview, tab_factors, tab_segments, tab_ops, tab_data = st.tabs(
    ["Vue d’ensemble", " Facteurs", " Segments", " Opérations", " Données"]
)

# ---------- 8.1 Vue d’ensemble ----------
with tab_overview:
    c1, c2 = st.columns(2, gap="large")

    # Répartition Satisfaction
    with c1:
        st.subheader("Répartition de la satisfaction")
        if "Satisfaction" in f.columns and not f.empty:
            counts = (
                f["Satisfaction"]
                .value_counts(dropna=True)
                .rename_axis("Satisfaction")
                .reset_index(name="Count")
                .sort_values("Satisfaction")
            )
            fig, ax = plt.subplots(figsize=(5.4, 3.2))
            palette = [COLOR_KO if v == "Neutral or Dissatisfied" else COLOR_OK for v in counts["Satisfaction"]]
            sns.barplot(data=counts, x="Satisfaction", y="Count", palette=palette, ax=ax)
            ax.set_xlabel(""); ax.set_ylabel("Nb de personnes", color=TEXT_COL)
            ax.set_title("Satisfaction globale", pad=8, color=TEXT_COL)
            ax.grid(axis="y", alpha=0.25)
            for p in ax.patches:
                h = p.get_height() if np.isfinite(p.get_height()) else 0
                ax.annotate(f"{int(h)}", (p.get_x()+p.get_width()/2, h),
                            ha="center", va="bottom", fontsize=9, color=TEXT_COL)
            st.pyplot(fig, clear_figure=True)
        else:
            st.info("Aucune donnée après filtrage.")

    # Compteurs synthétiques
    with c2:
        st.subheader("Satisfaits vs Non satisfaits")
        if "Satisfaction" in f.columns and not f.empty:
            satisfied    = int((f["Satisfaction"] == "Satisfied").sum())
            dissatisfied = int((f["Satisfaction"] == "Neutral or Dissatisfied").sum())
        else:
            satisfied = dissatisfied = 0
        col_ok, col_ko = st.columns(2)
        with col_ok:
            st.success(f"✅ Satisfaits : **{str(f'{satisfied:,}').replace(',', ' ')}**")
        with col_ko:
            st.error(f"❌ Non satisfaits : **{str(f'{dissatisfied:,}').replace(',', ' ')}**")
        if total:
            st.info(f"📈 Opportunité d'amélioration : {(dissatisfied/total)*100:.1f}% des personnes")

# ---------- 8.2 Facteurs ----------
with tab_factors:
    st.subheader("Facteurs de service les plus liés à la satisfaction (Top 6)")
    candidate_dims = [
        "Departure and Arrival Time Convenience","Ease of Online Booking","Check-in Service","Online Boarding",
        "Gate Location","On-board Service","Seat Comfort","Leg Room Service","Cleanliness","Food and Drink",
        "In-flight Service","In-flight Wifi Service","In-flight Entertainment","Baggage Handling"
    ]
    dims = [c for c in candidate_dims if c in f.columns]

    if not dims or "SatisfiedFlag" not in f.columns or f["SatisfiedFlag"].isna().all() or f.empty:
        st.info("Colonnes de service absentes ou cible vide après filtrage.")
    else:
        target = f["SatisfiedFlag"].astype(float)
        corr_df = pd.DataFrame({
            "Dimension": dims,
            "Corrélation": [f[c].astype(float).corr(target) for c in dims]
        }).dropna().sort_values("Corrélation", ascending=False).head(6)

        if corr_df.empty:
            st.info("Pas assez de données numériques pour calculer les corrélations.")
        else:
            fig2, ax2 = plt.subplots(figsize=(6.4, 3.2))
            ax2.hlines(y=corr_df["Dimension"], xmin=0, xmax=corr_df["Corrélation"], color=PRIMARY, linewidth=2)
            ax2.plot(corr_df["Corrélation"], corr_df["Dimension"], "o", color=COLOR_OK, markersize=7)
            ax2.axvline(0, color=MUTED, linewidth=1)
            ax2.set_xlabel("Corrélation avec la satisfaction", color=TEXT_COL); ax2.set_ylabel("")
            ax2.set_title("Top des drivers (corrélation, pas causalité)", pad=8, color=TEXT_COL)
            st.pyplot(fig2, clear_figure=True)

    # ================== Satisfaction vs Services en ligne (simple : score <moyenne vs ≥moyenne) ==================
    st.divider()
    st.markdown("###  Satisfaction client et services en ligne")

    

    online_cols = [c for c in ["Ease of Online Booking", "Online Check-in", "Online Boarding"] if c in f.columns]

    if len(online_cols) == 0 or f.empty or "SatisfiedFlag" not in f.columns:
        st.info("Aucune donnée disponible sur les services en ligne (ou cible manquante) après filtrage.")
    else:
        st.caption("Variables utilisées : " + " | ".join(online_cols))

        # Score moyen
        f["_OnlineScoreSimple"] = f[online_cols].astype(float).mean(axis=1)

        # Moyenne globale
        mean_score = f["_OnlineScoreSimple"].mean()

        # 2 groupes
        f["Online_Group"] = np.where(f["_OnlineScoreSimple"] < mean_score, "Score faible", "Score élevé")

        # Taux de satisfaction par groupe
        sat_by_group = (
            f.groupby("Online_Group")["SatisfiedFlag"]
            .mean().mul(100).round(1)
            .reset_index()
            .rename(columns={"SatisfiedFlag": "% de satisfaits"})
        )

       

        # Graphique
        fig_s, ax_s = plt.subplots(figsize=(5.2, 2.8))
        sns.barplot(data=sat_by_group, x="Online_Group", y="% de satisfaits",
                    palette=[COLOR_KO, COLOR_OK], ax=ax_s)
        for p in ax_s.patches:
            h = p.get_height()
            ax_s.annotate(f"{h:.1f}%", (p.get_x()+p.get_width()/2, h),
                          ha="center", va="bottom", color=TEXT_COL)
        ax_s.set_ylim(0, 100)
        ax_s.set_xlabel("Niveau de services en ligne")
        ax_s.set_ylabel("% de satisfaits")
        st.pyplot(fig_s, clear_figure=True)

    

        # Nettoyage colonnes temporaires
        f.drop(columns=["_OnlineScoreSimple", "Online_Group"], inplace=True, errors="ignore")

# ---------- 8.3 Segments ----------
with tab_segments:
    st.subheader("Comparaisons par segments (sur les personnes filtrées)")
    col_a, col_b, col_c = st.columns(3)

    if "Age Band" in f.columns and not f.empty:
        with col_a:
            seg_age = f.groupby("Age Band", observed=True)["SatisfiedFlag"].mean().mul(100).reset_index()
            fig_a, ax_a = plt.subplots(figsize=(4.2, 2.8))
            sns.barplot(data=seg_age, x="Age Band", y="SatisfiedFlag",
                        palette="crest" if DARK else "Pastel2", ax=ax_a)
            ax_a.set_ylabel("% Satisfaits", color=TEXT_COL); ax_a.set_xlabel("")
            ax_a.set_title("Par tranche d’âge", pad=6, color=TEXT_COL)
            ax_a.grid(axis="y", alpha=0.25)
            st.pyplot(fig_a, clear_figure=True)

    if "Class" in f.columns and not f.empty:
        with col_b:
            seg_class = f.groupby("Class", observed=True)["SatisfiedFlag"].mean().mul(100).reset_index()
            fig_b, ax_b = plt.subplots(figsize=(4.2, 2.8))
            sns.barplot(data=seg_class, x="Class", y="SatisfiedFlag",
                        palette="flare" if DARK else "Set2", ax=ax_b)
            ax_b.set_ylabel("% Satisfaits", color=TEXT_COL); ax_b.set_xlabel("")
            ax_b.set_title("Par classe", pad=6, color=TEXT_COL)
            ax_b.grid(axis="y", alpha=0.25)
            st.pyplot(fig_b, clear_figure=True)

    if "Customer Type" in f.columns and not f.empty:
        with col_c:
            seg_cust = f.groupby("Customer Type", observed=True)["SatisfiedFlag"].mean().mul(100).reset_index()
            fig_c, ax_c = plt.subplots(figsize=(4.2, 2.8))
            sns.barplot(data=seg_cust, x="Customer Type", y="SatisfiedFlag",
                        palette="mako" if DARK else "Set3", ax=ax_c)
            ax_c.set_ylabel("% Satisfaits", color=TEXT_COL); ax_c.set_xlabel("")
            ax_c.set_title("Par type de client", pad=6, color=TEXT_COL)
            ax_c.grid(axis="y", alpha=0.25)
            st.pyplot(fig_c, clear_figure=True)

# ---------- 8.4 Opérations ----------
with tab_ops:
    st.subheader("Impact opérationnel (retards & distance) ")

    # ===================  ANALYSE UNIQUE DES RETARDS  ===================
    st.markdown("###  Impact des retards sur la satisfaction (analyse complète)")
    if {"Departure Delay","Arrival Delay","SatisfiedFlag","Satisfaction"}.issubset(f.columns) and not f.empty:

        # 1) Corrélations (plus c'est négatif → plus ça dégrade la satisfaction)
        sat_num = f["SatisfiedFlag"].astype(float)
        corr_dep = f["Departure Delay"].corr(sat_num)
        corr_arr = f["Arrival Delay"].corr(sat_num)

        # 2) Écarts moyens entre NonSat et Sat (en minutes)
        grp_mean = f.groupby("Satisfaction")[["Departure Delay","Arrival Delay"]].mean(numeric_only=True)
        try:
            delta_dep = grp_mean.loc["Neutral or Dissatisfied","Departure Delay"] - grp_mean.loc["Satisfied","Departure Delay"]
            delta_arr = grp_mean.loc["Neutral or Dissatisfied","Arrival Delay"]  - grp_mean.loc["Satisfied","Arrival Delay"]
        except KeyError:
            delta_dep = np.nan
            delta_arr = np.nan

        # 3) KPIs
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Corr(Départ ↔ Satisfaction)", f"{corr_dep:.3f}")
        c2.metric("Corr(Arrivée ↔ Satisfaction)", f"{corr_arr:.3f}")
        c3.metric("Δ retard départ (NonSat − Sat)", f"{delta_dep:.1f} min")
        c4.metric("Δ retard arrivée (NonSat − Sat)", f"{delta_arr:.1f} min")

        # 5) % de satisfaction par tranches de retard — Départ vs Arrivée
        bins   = [-1, 0, 5, 15, 60, 180, np.inf]
        labels = ["≤0 min","1–5 min","6–15 min","16–60 min","61–180 min",">180 min"]

        f["_dep_bucket"] = pd.cut(f["Departure Delay"], bins=bins, labels=labels)
        f["_arr_bucket"] = pd.cut(f["Arrival Delay"],  bins=bins, labels=labels)

        sat_dep = f.groupby("_dep_bucket", observed=True)["SatisfiedFlag"].mean().mul(100).round(1).reindex(labels)
        sat_arr = f.groupby("_arr_bucket", observed=True)["SatisfiedFlag"].mean().mul(100).round(1).reindex(labels)

        fig_line, ax_line = plt.subplots(figsize=(7.6, 3.4))
        ax_line.plot(sat_dep.index, sat_dep.values, marker="o", linewidth=2.2, color=PRIMARY,      label="Départ")
        ax_line.plot(sat_arr.index, sat_arr.values, marker="o", linewidth=2.2, color=COLOR_KO,     label="Arrivée")
        for x, y in zip(sat_dep.index, sat_dep.values):
            if np.isfinite(y): ax_line.text(x, y+1.2, f"{y:.0f}%", ha="center", va="bottom", fontsize=9, color=TEXT_COL)
        for x, y in zip(sat_arr.index, sat_arr.values):
            if np.isfinite(y): ax_line.text(x, y-3.0, f"{y:.0f}%", ha="center", va="top", fontsize=9, color=TEXT_COL)

        ax_line.set_ylim(0, 100)
        ax_line.set_ylabel("% de satisfaction", color=TEXT_COL)
        ax_line.set_xlabel("Tranches de retard")
        ax_line.set_title("Satisfaction selon les tranches de retard — Départ vs Arrivée", color=TEXT_COL, pad=6)
        ax_line.grid(alpha=0.25); ax_line.legend()
        st.pyplot(fig_line, clear_figure=True)

        # Nettoyage colonnes temporaires
        f.drop(columns=["_dep_bucket","_arr_bucket"], inplace=True, errors="ignore")
    else:
        st.info("Colonnes ou données de retard indisponibles après filtrage.")

    st.divider()

    # ===================  IMPACT DE LA DISTANCE  ===================
    st.markdown("###  Impact de la distance de vol sur la satisfaction")
    if {"Flight Distance","SatisfiedFlag"}.issubset(f.columns) and not f.empty:

        # 1) Corrélation Distance ↔ Satisfaction
        corr_dist = f["Flight Distance"].corr(f["SatisfiedFlag"].astype(float))
        st.metric("Corr(Distance ↔ Satisfaction)", f"{corr_dist:.3f}")

        # 2) Classes de distance (km)
        dist_bins   = [0, 300, 800, 1500, 3000, np.inf]
        dist_labels = ["0–300 km","300–800","800–1500","1500–3000","3000+"]

        f["_dist_bucket"] = pd.cut(f["Flight Distance"], dist_bins, labels=dist_labels)

        # 3) % satisfaction par classe de distance
        sat_by_dist = (
            f.groupby("_dist_bucket", observed=True)["SatisfiedFlag"]
             .mean().mul(100).round(1)
             .reindex(dist_labels)
        )

        fig_d, ax_d = plt.subplots(figsize=(7.6, 3.2))
        sns.barplot(x=sat_by_dist.index, y=sat_by_dist.values,
                    palette="viridis", ax=ax_d)
        # Annotations des barres
        for p, v in zip(ax_d.patches, sat_by_dist.values):
            if np.isfinite(v):
                ax_d.annotate(f"{v:.0f}%", (p.get_x()+p.get_width()/2, v),
                              ha="center", va="bottom", fontsize=9, color=TEXT_COL, xytext=(0,3), textcoords="offset points")
        ax_d.set_ylabel("% de satisfaction", color=TEXT_COL)
        ax_d.set_xlabel("Distance de vol")
        ax_d.set_title("Satisfaction par classe de distance", color=TEXT_COL, pad=6)
        ax_d.grid(axis="y", alpha=0.25)
        st.pyplot(fig_d, clear_figure=True)

        # 4) Conclusion automatique
        if corr_dist > 0:
            concl = " Plus la distance est grande, plus la satisfaction *augmente*."
        elif corr_dist < 0:
            concl = " Plus la distance est grande, plus la satisfaction *diminue*."
        else:
            concl = "Relation faible ou nulle entre distance et satisfaction."
        st.success(concl)

        # Nettoyage
        f.drop(columns=["_dist_bucket"], inplace=True, errors="ignore")
    else:
        st.info("Colonnes ou données de distance indisponibles après filtrage.")

# ---------- 8.5 Données ----------
with tab_data:
    st.subheader(" Aperçu des données filtrées")
    if not f.empty:
        st.write(f"**{len(f):,}** lignes (après filtres) — affichage des **10 premières** :", unsafe_allow_html=True)
        st.dataframe(f.head(10), use_container_width=True)
    else:
        st.info("Aucune donnée après filtrage.")