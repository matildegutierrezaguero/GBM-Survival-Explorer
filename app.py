from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

try:
    import plotly.graph_objects as go
except Exception:
    go = None


APP_TITLE = "Glioblastoma Survival and Genomic Analysis"
APP_SUBTITLE = (
    "Clinical research visualization prototype for survival, molecular and genomic "
    "exploration in glioblastoma."
)



DATA_DIR = Path("data")
FIGURES_DIR = Path("figures")
ASSETS_DIR = Path("assets")
DEUSTO_LOGO = ASSETS_DIR / "deusto_logo.png"


st.set_page_config(
    page_title="GBM Survival Explorer",
    layout="wide",
    initial_sidebar_state="expanded",
)


st.markdown(
    """
    <style>
    html, body, [class*="css"] {
        font-family: Calibri, Arial, sans-serif;
        color: #161B22;
        background-color: #FFFFFF;
    }

    .main {
        background-color: #FFFFFF;
    }

    .block-container {
        padding-top: 3.2rem;
        padding-bottom: 2rem;
        max-width: 1350px;
    }

    h1, h2, h3 {
        font-family: Calibri, Arial, sans-serif;
        color: #161B22;
        font-weight: 600;
    }

    .institution-label {
        font-size: 0.78rem;
        color: #5B6472;
        text-transform: uppercase;
        letter-spacing: 0.07em;
        margin-bottom: 0.45rem;
    }

    .hero-title {
        font-size: 2.15rem;
        font-weight: 600;
        color: #161B22;
        margin-bottom: 0.30rem;
        line-height: 1.22;
    }

    .hero-subtitle {
        font-size: 1.02rem;
        color: #4B5563;
        margin-bottom: 1.1rem;
        max-width: 1040px;
        line-height: 1.48;
    }

    .section-card {
        background-color: #FFFFFF;
        padding: 1.05rem 1.15rem;
        border-radius: 2px;
        border: 1px solid #C9CED6;
        box-shadow: none;
        margin-bottom: 1rem;
        line-height: 1.52;
    }

    .clinical-panel {
        background-color: #F7F8FA;
        padding: 1rem 1.1rem;
        border-radius: 2px;
        border: 1px solid #D4D8DF;
        margin-bottom: 1rem;
        line-height: 1.52;
    }

    .info-box {
        background-color: #F6F7F8;
        border-left: 4px solid #39485A;
        padding: 0.9rem 1rem;
        border-radius: 2px;
        margin-top: 1rem;
        margin-bottom: 1rem;
        color: #161B22;
        line-height: 1.52;
    }

    .warning-box {
        background-color: #FBFAF8;
        border-left: 4px solid #7A3416;
        padding: 0.9rem 1rem;
        border-radius: 2px;
        margin-top: 1rem;
        margin-bottom: 1rem;
        color: #161B22;
        line-height: 1.52;
    }

    .method-box {
        background-color: #FFFFFF;
        border: 1px solid #C9CED6;
        border-left: 4px solid #1F2937;
        padding: 0.9rem 1rem;
        border-radius: 2px;
        margin-top: 0.8rem;
        margin-bottom: 1rem;
        line-height: 1.52;
    }

    .footer-note {
        color: #5B6472;
        font-size: 0.84rem;
        border-top: 1px solid #D6D9DE;
        margin-top: 2rem;
        padding-top: 1rem;
    }

    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #D1D5DB;
        padding: 0.85rem;
        border-radius: 2px;
        box-shadow: none;
    }

    div[data-testid="stMetricValue"] {
        font-size: 1.42rem;
        color: #161B22;
    }

    div[data-testid="stSidebar"] {
        background-color: #F7F8FA;
        border-right: 1px solid #D1D5DB;
    }

    button {
        border-radius: 2px !important;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 0.15rem;
    }

    .stTabs [data-baseweb="tab"] {
        border-radius: 2px 2px 0px 0px;
        padding: 0.55rem 0.85rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


CLINICAL_VARIABLE_DICTIONARY = {
    "Patient ID": {
        "display": "Patient ID",
        "type": "Identifier",
        "meaning": "Unique identifier assigned to each patient, ensuring traceability while maintaining anonymity.",
        "use": "Used to link the information belonging to the same patient across the clinical and analytical datasets.",
        "interpretation": "This variable has no biological or prognostic meaning and is not used as a predictor."
    },
    "Diagnosis Age": {
        "display": "Diagnosis Age",
        "type": "Clinical variable",
        "meaning": "Age of the patient at the time of diagnosis.",
        "use": "Used as a clinical prognostic variable and as the basis for age-group stratification.",
        "interpretation": "Older age is generally associated with poorer survival in glioblastoma cohorts."
    },
    "Sex": {
        "display": "Sex",
        "type": "Clinical variable",
        "meaning": "Biological sex of the patient, recorded as Male or Female.",
        "use": "Used to describe the cohort and explore survival differences between sex groups.",
        "interpretation": "Any observed association should be interpreted as subgroup-level and not as causal."
    },
    "therapy": {
        "display": "Therapy",
        "type": "Treatment variable",
        "meaning": "Treatment received by the patient, including combinations of radiotherapy and chemotherapy.",
        "use": "Used to explore survival patterns across treatment groups.",
        "interpretation": "Therapy associations are observational and may be influenced by clinical selection criteria."
    },
    "Gene Expression Subtype": {
        "display": "Gene Expression Subtype",
        "type": "Molecular classification",
        "meaning": "Molecular classification of the tumour, such as mesenchymal, classical, proneural, neural, G-CIMP or unknown.",
        "use": "Used to characterize molecular heterogeneity within the glioblastoma cohort.",
        "interpretation": "Expression subtypes may reflect different biological tumour programmes."
    },
    "IDH1 Mutation": {
        "display": "IDH1 Mutation",
        "type": "Molecular marker",
        "meaning": "Mutation profile of the IDH1 gene, which can be wild-type or specific mutations such as R132H.",
        "use": "Used as a molecular variable in survival analysis.",
        "interpretation": "IDH1-mutant gliomas usually differ biologically and prognostically from IDH-wildtype tumours."
    },
    "MGMT Status": {
        "display": "MGMT Status",
        "type": "Molecular marker",
        "meaning": "Indicates whether the MGMT gene promoter is methylated, unmethylated or unknown.",
        "use": "Used as a clinically relevant molecular variable in survival analysis.",
        "interpretation": "MGMT promoter methylation is commonly associated with better response to temozolomide-based therapy."
    },
    "G-CIMP  Methylation": {
        "display": "G-CIMP Methylation",
        "type": "Molecular phenotype",
        "meaning": "Classification based on CpG island methylation phenotype, which can be non-G-CIMP or G-CIMP.",
        "use": "Used to define molecular groups for gene expression and cellular signature analysis.",
        "interpretation": "G-CIMP tumours represent a molecularly distinct subgroup with different biological and clinical behaviour."
    },
    "Fraction Genome Altered": {
        "display": "Fraction Genome Altered",
        "type": "Genomic instability variable",
        "meaning": "Continuous variable representing the proportion of the genome affected by copy-number alterations.",
        "use": "Used as a genomic descriptor of tumour alteration burden.",
        "interpretation": "Higher values may indicate greater genomic disruption, but interpretation is exploratory."
    },
    "Overall Survival (Months)": {
        "display": "Overall Survival (Months)",
        "type": "Survival time variable",
        "meaning": "Time from diagnosis to death or last follow-up, measured in months.",
        "use": "Main time variable used in Kaplan-Meier analysis, log-rank testing and Cox models.",
        "interpretation": "Longer values indicate longer observed survival or follow-up time."
    },
    "Overall Survival Status": {
        "display": "Overall Survival Status",
        "type": "Survival event variable",
        "meaning": "Event indicator specifying whether the patient is deceased or censored.",
        "use": "Used to define whether the survival endpoint was observed or censored.",
        "interpretation": "Deceased patients are counted as events; censored patients contribute follow-up time without an observed death event."
    },
    "Disease Free (Months)": {
        "display": "Disease Free (Months)",
        "type": "Disease-free survival time variable",
        "meaning": "Time from initial treatment to disease recurrence, progression or last disease-free follow-up.",
        "use": "Included as an additional clinical outcome variable in the cleaned dataset.",
        "interpretation": "This variable describes recurrence/progression-free follow-up rather than overall survival."
    },
    "Disease Free Status": {
        "display": "Disease Free Status",
        "type": "Disease-free survival event variable",
        "meaning": "Indicator of recurrence/progression or censoring.",
        "use": "Used to describe whether disease recurrence or progression was observed.",
        "interpretation": "This variable is separate from overall survival status."
    },
}


CLINICAL_COLUMNS = list(CLINICAL_VARIABLE_DICTIONARY.keys())


DE_COLUMN_DICTIONARY = {
    "gene": {
        "display": "Gene",
        "meaning": "Gene symbol or gene identifier included in the differential expression analysis.",
        "interpretation": "Each row of the table corresponds to one gene."
    },
    "Gene": {
        "display": "Gene",
        "meaning": "Gene symbol or gene identifier included in the differential expression analysis.",
        "interpretation": "Each row of the table corresponds to one gene."
    },
    "log2FC": {
        "display": "log2 fold change",
        "meaning": "Expression difference between G-CIMP and non-G-CIMP tumours expressed on a log2 scale.",
        "interpretation": "Positive values indicate higher expression in G-CIMP; negative values indicate higher expression in non-G-CIMP. A value of 1 is approximately a two-fold increase, and -1 is approximately a two-fold decrease."
    },
    "log2_fold_change": {
        "display": "log2 fold change",
        "meaning": "Expression difference between G-CIMP and non-G-CIMP tumours expressed on a log2 scale.",
        "interpretation": "Positive values indicate higher expression in G-CIMP; negative values indicate higher expression in non-G-CIMP. A value of 1 is approximately a two-fold increase, and -1 is approximately a two-fold decrease."
    },
    "fold_change": {
        "display": "Fold change",
        "meaning": "Linear-scale expression ratio derived from the log2 fold change.",
        "interpretation": "Values above 1 indicate higher expression in G-CIMP; values below 1 indicate higher expression in non-G-CIMP. For example, 2 means approximately double expression in G-CIMP, while 0.5 means approximately half."
    },
    "Fold Change": {
        "display": "Fold change",
        "meaning": "Linear-scale expression ratio derived from the log2 fold change.",
        "interpretation": "Values above 1 indicate higher expression in G-CIMP; values below 1 indicate higher expression in non-G-CIMP. For example, 2 means approximately double expression in G-CIMP, while 0.5 means approximately half."
    },
    "p_value": {
        "display": "Raw p-value",
        "meaning": "Unadjusted statistical p-value from the gene-level comparison.",
        "interpretation": "Smaller values indicate stronger evidence of differential expression before correcting for multiple comparisons."
    },
    "p-value": {
        "display": "Raw p-value",
        "meaning": "Unadjusted statistical p-value from the gene-level comparison.",
        "interpretation": "Smaller values indicate stronger evidence of differential expression before correcting for multiple comparisons."
    },
    "adj_p_value_BH": {
        "display": "Adjusted p-value / FDR",
        "meaning": "Benjamini-Hochberg adjusted p-value, used to control the false discovery rate across many genes.",
        "interpretation": "This is the main significance value to consider when many genes are tested at the same time."
    },
    "adjusted_p_value": {
        "display": "Adjusted p-value / FDR",
        "meaning": "Multiple-testing adjusted p-value.",
        "interpretation": "This is the main significance value to consider when many genes are tested at the same time."
    },
    "significance": {
        "display": "Significance label",
        "meaning": "Categorical label assigned using the selected fold-change and adjusted p-value thresholds.",
        "interpretation": "Labels such as Up or Down indicate significant overexpression in one group. NS means not significant under the thresholds used in the analysis."
    },
    "relevance_score": {
        "display": "Relevance score",
        "meaning": "Ranking score that combines statistical evidence and effect size to prioritize genes for visualization and interpretation.",
        "interpretation": "Higher values indicate genes that are more relevant for this exploratory comparison. It is not a clinical score."
    },
}


@st.cache_data
def read_csv_if_exists(path: Path, index_col=None) -> pd.DataFrame:
    if path.exists():
        return pd.read_csv(path, index_col=index_col)
    return pd.DataFrame()


@st.cache_data
def load_data() -> dict:
    return {
        "metadata": read_csv_if_exists(DATA_DIR / "00_app_metadata.csv"),
        "clinical": read_csv_if_exists(DATA_DIR / "01_data_clean.csv"),
        "survival": read_csv_if_exists(DATA_DIR / "02_survival_app_data.csv"),
        "km_summary": read_csv_if_exists(DATA_DIR / "03_clinical_km_summary.csv"),
        "logrank": read_csv_if_exists(DATA_DIR / "04_clinical_logrank_results.csv"),
        "clinical_cox": read_csv_if_exists(DATA_DIR / "05_clinical_cox_results.csv"),
        "mutation_general": read_csv_if_exists(DATA_DIR / "06_survival_mutation_general.csv"),
        "mutation_burden": read_csv_if_exists(DATA_DIR / "07_profiled_mutation_burden.csv"),
        "mutation_burden_summary": read_csv_if_exists(DATA_DIR / "08_km_burden_summary.csv"),
        "mutation_cox": read_csv_if_exists(DATA_DIR / "09_mutation_cox_results.csv"),
        "top_mutated_genes": read_csv_if_exists(DATA_DIR / "10_top_mutated_genes.csv"),
        "de_results": read_csv_if_exists(DATA_DIR / "11_de_results_gcimp.csv"),
        "volcano": read_csv_if_exists(DATA_DIR / "12_volcano_data.csv"),
        "heatmap": read_csv_if_exists(DATA_DIR / "13_heatmap_top20_matrix.csv", index_col=0),
        "threshold_summary": read_csv_if_exists(DATA_DIR / "13b_threshold_summary_gcimp.csv"),
        "gene_clusters": read_csv_if_exists(DATA_DIR / "14_gene_cluster_table.csv"),
        "gene_annotation": read_csv_if_exists(DATA_DIR / "15_top_gene_interpretation_c8_c6.csv"),
        "cluster_signature_summary": read_csv_if_exists(DATA_DIR / "16_dendrogram_cluster_c8_c6_summary.csv"),
        "candidate_signatures": read_csv_if_exists(DATA_DIR / "17_candidate_signatures_table.csv"),
        "signature_tests": read_csv_if_exists(DATA_DIR / "18_signature_tests.csv"),
        "signature_metadata": read_csv_if_exists(DATA_DIR / "19_signature_score_metadata.csv"),
        "signature_km": read_csv_if_exists(DATA_DIR / "20_signature_km_data.csv"),
        "signature_km_summary": read_csv_if_exists(DATA_DIR / "21_signature_km_summary.csv"),
        "mutation_correlation": read_csv_if_exists(DATA_DIR / "22_mutation_correlation_results.csv"),
        "mutation_group_tests": read_csv_if_exists(DATA_DIR / "23_mutation_group_tests.csv"),
    }

def get_colab_spearman_results() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "Variable": "Diagnosis Age",
                "N": 541,
                "Spearman rho": 0.276,
                "p-value": 0.0000,
                "Direction": "Positive",
                "Interpretation": "Weak association",
            },
            {
                "Variable": "Fraction Genome Altered",
                "N": 541,
                "Spearman rho": -0.003,
                "p-value": 0.9437,
                "Direction": "Negative",
                "Interpretation": "Negligible association",
            },
            {
                "Variable": "Overall Survival (Months)",
                "N": 541,
                "Spearman rho": -0.180,
                "p-value": 0.0000,
                "Direction": "Negative",
                "Interpretation": "Weak association",
            },
        ]
    )


def get_colab_kruskal_results() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "Variable": "IDH1 Mutation",
                "N": 541,
                "Groups tested": 3,
                "Kruskal-Wallis H": 123.644,
                "p-value": 0.0000,
                "Epsilon squared": 0.227,
                "Interpretation": "Large effect",
            },
            {
                "Variable": "MGMT Status",
                "N": 541,
                "Groups tested": 3,
                "Kruskal-Wallis H": 27.082,
                "p-value": 0.0000,
                "Epsilon squared": 0.047,
                "Interpretation": "Small effect",
            },
            {
                "Variable": "G-CIMP  Methylation",
                "N": 541,
                "Groups tested": 3,
                "Kruskal-Wallis H": 10.597,
                "p-value": 0.0050,
                "Epsilon squared": 0.016,
                "Interpretation": "Small effect",
            },
            {
                "Variable": "Gene Expression Subtype",
                "N": 541,
                "Groups tested": 6,
                "Kruskal-Wallis H": 6.168,
                "p-value": 0.2902,
                "Epsilon squared": 0.002,
                "Interpretation": "Negligible effect",
            },
            {
                "Variable": "Sex",
                "N": 541,
                "Groups tested": 2,
                "Kruskal-Wallis H": 0.044,
                "p-value": 0.8338,
                "Epsilon squared": 0.000,
                "Interpretation": "Negligible effect",
            },
        ]
    )


def format_p_value(value) -> str:
    try:
        value = float(value)
    except Exception:
        return "Not available"

    if np.isnan(value):
        return "Not available"

    if value < 0.0001:
        return "< 0.0001"
    return f"{value:.4f}"


def format_number(value, decimals: int = 3) -> str:
    try:
        value = float(value)
    except Exception:
        return "Not available"

    if np.isnan(value):
        return "Not available"

    return f"{value:.{decimals}f}"


def show_png(path: Path, caption: str | None = None, width: int | None = None) -> bool:
    if path.exists():
        if width is None:
            st.image(str(path), caption=caption, use_container_width=True)
        else:
            st.image(str(path), caption=caption, width=width)
        return True
    return False


def show_html(
    path: Path,
    height: int = 1250,
    plot_height: int = 900,
    min_width: int = 1400,
    margin_left: int = 100,
    margin_right: int = 220,
    margin_top: int = 80,
    margin_bottom: int = 100,
) -> bool:
    """
    Render exported Plotly HTML figures inside Streamlit without cropping.

    Streamlit displays HTML components inside an iframe. Plotly figures exported
    from notebooks often keep fixed dimensions, so legends, axis labels or long
    category names can be cut. This function injects CSS and JavaScript into the
    exported HTML to force a larger canvas, visible SVG overflow and internal
    scrolling when needed.
    """
    if not path.exists():
        return False

    with open(path, "r", encoding="utf-8") as file:
        html = file.read()

    css_injection = f"""
    <style>
        html, body {{
            margin: 0 !important;
            padding: 0 !important;
            width: 100% !important;
            min-width: {min_width}px !important;
            min-height: {plot_height + 80}px !important;
            overflow: auto !important;
            background: #FFFFFF !important;
        }}

        .plotly-graph-div,
        .js-plotly-plot,
        .plot-container,
        .svg-container {{
            width: {min_width}px !important;
            max-width: none !important;
            min-width: {min_width}px !important;
            height: {plot_height}px !important;
            min-height: {plot_height}px !important;
        }}

        .main-svg,
        .cartesianlayer,
        .legend,
        svg {{
            overflow: visible !important;
        }}
    </style>
    """

    js_injection = f"""
    <script>
        function forcePlotlyFigureSize() {{
            const plots = document.querySelectorAll('.plotly-graph-div');

            plots.forEach(function(plot) {{
                plot.style.width = '{min_width}px';
                plot.style.minWidth = '{min_width}px';
                plot.style.height = '{plot_height}px';
                plot.style.minHeight = '{plot_height}px';

                if (window.Plotly) {{
                    window.Plotly.relayout(plot, {{
                        autosize: false,
                        width: {min_width},
                        height: {plot_height},
                        'margin.l': {margin_left},
                        'margin.r': {margin_right},
                        'margin.t': {margin_top},
                        'margin.b': {margin_bottom}
                    }});
                    window.Plotly.Plots.resize(plot);
                }}
            }});
        }}

        window.addEventListener('load', forcePlotlyFigureSize);
        window.addEventListener('resize', forcePlotlyFigureSize);
        document.addEventListener('DOMContentLoaded', forcePlotlyFigureSize);
        setTimeout(forcePlotlyFigureSize, 300);
        setTimeout(forcePlotlyFigureSize, 900);
        setTimeout(forcePlotlyFigureSize, 1800);
        setTimeout(forcePlotlyFigureSize, 3000);
    </script>
    """

    lower_html = html.lower()

    if "</head>" in lower_html:
        head_index = lower_html.rfind("</head>")
        html = html[:head_index] + css_injection + html[head_index:]
    else:
        html = css_injection + html

    lower_html = html.lower()

    if "</body>" in lower_html:
        body_index = lower_html.rfind("</body>")
        html = html[:body_index] + js_injection + html[body_index:]
    else:
        html = html + js_injection

    components.html(html, height=height, scrolling=True)
    return True


def find_first_existing_column(df: pd.DataFrame, candidates: list[str]) -> str | None:
    """Return the first candidate column present in a DataFrame, ignoring case."""
    if df.empty:
        return None

    exact = {str(col): col for col in df.columns}
    lower = {str(col).lower(): col for col in df.columns}

    for candidate in candidates:
        if candidate in exact:
            return exact[candidate]
        if candidate.lower() in lower:
            return lower[candidate.lower()]

    return None


def find_column_containing(df: pd.DataFrame, required_terms: list[str], excluded_terms: list[str] | None = None) -> str | None:
    """Find a column whose name contains all required terms and none of the excluded terms."""
    if df.empty:
        return None

    excluded_terms = excluded_terms or []
    for col in df.columns:
        name = str(col).lower()
        if all(term.lower() in name for term in required_terms) and not any(term.lower() in name for term in excluded_terms):
            return col

    return None


def make_numeric(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series, errors="coerce")


def render_interactive_volcano_plot(volcano: pd.DataFrame) -> bool:
    """
    Render the volcano plot directly with Streamlit + Plotly.

    This avoids the iframe-cropping problem produced by exported Plotly HTML files.
    """
    if go is None or volcano.empty:
        return False

    x_col = find_first_existing_column(
        volcano,
        [
            "log2FC_G_CIMP_vs_non_G_CIMP",
            "log2FC",
            "log2_fold_change",
            "log2FoldChange",
            "log2_foldchange",
            "logFC",
        ],
    ) or find_column_containing(volcano, ["log2"])

    gene_col = find_first_existing_column(
        volcano,
        ["Gene", "gene", "gene_symbol", "symbol", "Gene Symbol", "genes"],
    )

    significance_col = find_first_existing_column(
        volcano,
        ["significance", "signif", "Significance", "category", "regulation", "direction"],
    )

    y_col = find_first_existing_column(
        volcano,
        [
            "minus_log10_adj_p_value",
            "neg_log10_adj_p_value",
            "neg_log10_adj_p",
            "-log10(adj_p_value_BH)",
            "-log10_adj_p_value",
            "neg_log10_padj",
            "neg_log10_p_value",
            "minus_log10_p_value",
        ],
    ) or find_column_containing(volcano, ["log10"], excluded_terms=["log2"])

    adj_col = find_first_existing_column(
        volcano,
        [
            "adj_p_value_BH",
            "adjusted_p_value",
            "adj_pvalue",
            "p_adj",
            "p_adj_BH",
            "padj",
            "FDR",
            "fdr",
            "q_value",
            "qvalue",
        ],
    )

    p_col = find_first_existing_column(volcano, ["p_value", "p-value", "pvalue", "p"])

    if x_col is None:
        return False

    df = volcano.copy()
    df[x_col] = make_numeric(df[x_col])

    if y_col is not None:
        df[y_col] = make_numeric(df[y_col])
    elif adj_col is not None:
        safe_adj = make_numeric(df[adj_col]).replace(0, np.nan)
        df["minus_log10_adjusted_p_value"] = -np.log10(safe_adj)
        y_col = "minus_log10_adjusted_p_value"
    elif p_col is not None:
        safe_p = make_numeric(df[p_col]).replace(0, np.nan)
        df["minus_log10_p_value"] = -np.log10(safe_p)
        y_col = "minus_log10_p_value"
    else:
        return False

    df = df.replace([np.inf, -np.inf], np.nan).dropna(subset=[x_col, y_col])
    if df.empty:
        return False

    if gene_col is None:
        df["Gene"] = "Gene " + (df.index.astype(str))
        gene_col = "Gene"

    if significance_col is None:
        if adj_col is not None:
            adj = make_numeric(df[adj_col])
            df["significance"] = np.where(
                (adj < 0.05) & (df[x_col] >= 1),
                "Higher in G-CIMP",
                np.where(
                    (adj < 0.05) & (df[x_col] <= -1),
                    "Higher in non-G-CIMP",
                    "NS",
                ),
            )
        else:
            df["significance"] = "Gene"
        significance_col = "significance"

    x_title = "log2 fold change: G-CIMP vs non-G-CIMP"
    y_title = "-log10 adjusted p-value" if adj_col is not None or "adjust" in str(y_col).lower() else "-log10 p-value"

    fig = go.Figure()

    category_order = list(pd.Series(df[significance_col].astype(str)).dropna().unique())
    for category in category_order:
        sub = df[df[significance_col].astype(str) == category]
        fig.add_trace(
            go.Scattergl(
                x=sub[x_col],
                y=sub[y_col],
                mode="markers",
                name=str(category),
                text=sub[gene_col].astype(str),
                customdata=np.stack(
                    [
                        make_numeric(sub[adj_col]).to_numpy() if adj_col in sub.columns else np.full(len(sub), np.nan),
                        make_numeric(sub[p_col]).to_numpy() if p_col in sub.columns else np.full(len(sub), np.nan),
                    ],
                    axis=-1,
                ),
                hovertemplate=(
                    "<b>%{text}</b><br>"
                    + x_title
                    + ": %{x:.3f}<br>"
                    + y_title
                    + ": %{y:.3f}<br>"
                    + "Adjusted p-value: %{customdata[0]:.3e}<br>"
                    + "Raw p-value: %{customdata[1]:.3e}<extra></extra>"
                ),
                marker={"size": 6, "opacity": 0.78},
            )
        )

    max_y = float(df[y_col].max()) if len(df) else 1.0
    y_line = None
    if adj_col is not None:
        y_line = -np.log10(0.05)

    fig.add_vline(x=-1, line_dash="dash", line_width=1, line_color="gray")
    fig.add_vline(x=1, line_dash="dash", line_width=1, line_color="gray")
    if y_line is not None and y_line <= max_y * 1.05:
        fig.add_hline(y=y_line, line_dash="dash", line_width=1, line_color="gray")

    x_abs = float(np.nanmax(np.abs(df[x_col]))) if len(df) else 2.0
    fig.update_layout(
        title="Volcano plot: G-CIMP vs non-G-CIMP",
        autosize=True,
        height=760,
        margin={"l": 90, "r": 210, "t": 80, "b": 90},
        legend={"title": "Significance", "orientation": "v", "x": 1.02, "xanchor": "left", "y": 1.0, "yanchor": "top"},
        xaxis={"title": x_title, "range": [-max(2, x_abs * 1.12), max(2, x_abs * 1.12)], "zeroline": True},
        yaxis={"title": y_title, "rangemode": "tozero"},
        hovermode="closest",
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"responsive": True, "displaylogo": False, "scrollZoom": True},
    )
    return True


def render_interactive_signature_ranking(signature_tests: pd.DataFrame) -> bool:
    """
    Render the validated top differential C8/C6 signature ranking directly with Streamlit + Plotly.

    The ranking follows the final Colab workflow:
    - Mann-Whitney U comparison of signature scores between G-CIMP and non-G-CIMP tumours.
    - Benjamini-Hochberg adjusted p-values.
    - Sorting by adjusted p-value and raw p-value.
    - Bar length represents the median difference: G-CIMP minus non-G-CIMP.
    """
    if go is None or signature_tests.empty:
        return False

    signature_col = find_first_existing_column(
        signature_tests,
        [
            "Signature",
            "signature",
            "signature_name",
            "signature_id",
            "Gene set",
            "Gene Set",
            "gene_set",
            "Term",
            "term",
            "name",
        ],
    ) or find_column_containing(signature_tests, ["signature"])

    collection_col = find_first_existing_column(
        signature_tests,
        [
            "Collection",
            "collection",
            "MSigDB_collection",
            "msigdb_collection",
            "gene_set_collection",
            "msigdb_category",
            "category",
        ],
    )

    diff_col = find_first_existing_column(
        signature_tests,
        [
            "difference_G_CIMP_minus_non_G_CIMP",
            "median_difference_G_CIMP_minus_non_G_CIMP",
            "score_difference_G_CIMP_minus_non_G_CIMP",
            "difference",
            "score_difference",
            "score_diff",
            "mean_difference",
            "delta_score",
        ],
    ) or find_column_containing(signature_tests, ["difference"])

    median_gcimp_col = find_first_existing_column(signature_tests, ["median_G_CIMP", "median_gcimp", "G_CIMP_median"])
    median_nongcimp_col = find_first_existing_column(
        signature_tests,
        ["median_non_G_CIMP", "median_non_gcimp", "non_G_CIMP_median", "median_non-G-CIMP"],
    )
    adj_col = find_first_existing_column(
        signature_tests,
        [
            "adj_p_value_BH",
            "adjusted_p_value",
            "adj_pvalue",
            "p_adj",
            "p_adj_BH",
            "padj",
            "FDR",
            "fdr",
            "q_value",
            "qvalue",
        ],
    )
    p_col = find_first_existing_column(signature_tests, ["p_value", "p-value", "pvalue", "p"])

    if signature_col is None:
        return False

    df = signature_tests.copy()

    if diff_col is None:
        if median_gcimp_col is not None and median_nongcimp_col is not None:
            df["difference_G_CIMP_minus_non_G_CIMP"] = (
                make_numeric(df[median_gcimp_col]) - make_numeric(df[median_nongcimp_col])
            )
            diff_col = "difference_G_CIMP_minus_non_G_CIMP"
        else:
            return False

    df[diff_col] = make_numeric(df[diff_col])
    if adj_col is not None:
        df[adj_col] = make_numeric(df[adj_col])
    if p_col is not None:
        df[p_col] = make_numeric(df[p_col])

    df = df.replace([np.inf, -np.inf], np.nan).dropna(subset=[signature_col, diff_col])
    if df.empty:
        return False

    if collection_col is None or collection_col == signature_col:
        def infer_collection_from_signature(signature_name: str) -> str:
            signature_name = str(signature_name).upper()
            if "C6" in signature_name or "KRAS" in signature_name or "MTOR" in signature_name or "AKT" in signature_name:
                return "C6"
            return "C8"
        df["Collection"] = df[signature_col].apply(infer_collection_from_signature)
        collection_col = "Collection"

    df[collection_col] = df[collection_col].astype(str).str.upper().str.strip()
    df[collection_col] = df[collection_col].replace(
        {
            "C8 CELL-TYPE SIGNATURES": "C8",
            "C8 CELL TYPE SIGNATURES": "C8",
            "C6 ONCOGENIC SIGNATURES": "C6",
            "C6 ONCOGENIC SIGNATURE": "C6",
        }
    )

    sort_cols = []
    ascending = []
    if adj_col is not None:
        sort_cols.append(adj_col)
        ascending.append(True)
    if p_col is not None:
        sort_cols.append(p_col)
        ascending.append(True)

    if sort_cols:
        plot_df = df.sort_values(sort_cols, ascending=ascending).head(20).copy()
    else:
        plot_df = df.assign(abs_difference=df[diff_col].abs()).sort_values("abs_difference", ascending=False).head(20).copy()

    plot_df = plot_df.iloc[::-1].copy()

    display_names = plot_df[signature_col].astype(str).str.replace("_", " ", regex=False).str.slice(0, 118)
    plot_df["signature_display"] = plot_df[collection_col].astype(str) + " · " + display_names

    color_map = {
        "C8": "#2563EB",
        "C6": "#E67E22",
    }

    fig = go.Figure()

    for collection in ["C8", "C6"]:
        sub = plot_df[plot_df[collection_col] == collection].copy()
        if sub.empty:
            continue

        custom_columns = [
            sub[signature_col].astype(str).to_numpy(),
            sub[collection_col].astype(str).to_numpy(),
        ]
        if median_gcimp_col is not None and median_gcimp_col in sub.columns:
            custom_columns.append(make_numeric(sub[median_gcimp_col]).to_numpy())
        else:
            custom_columns.append(np.full(len(sub), np.nan))
        if median_nongcimp_col is not None and median_nongcimp_col in sub.columns:
            custom_columns.append(make_numeric(sub[median_nongcimp_col]).to_numpy())
        else:
            custom_columns.append(np.full(len(sub), np.nan))
        if p_col is not None and p_col in sub.columns:
            custom_columns.append(make_numeric(sub[p_col]).to_numpy())
        else:
            custom_columns.append(np.full(len(sub), np.nan))
        if adj_col is not None and adj_col in sub.columns:
            custom_columns.append(make_numeric(sub[adj_col]).to_numpy())
        else:
            custom_columns.append(np.full(len(sub), np.nan))

        customdata = np.array(list(zip(*custom_columns)), dtype=object)

        fig.add_trace(
            go.Bar(
                x=sub[diff_col],
                y=sub["signature_display"],
                orientation="h",
                name=collection,
                marker={"color": color_map.get(collection, "#6B7280")},
                customdata=customdata,
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>"
                    "Collection: %{customdata[1]}<br>"
                    "Median G-CIMP: %{customdata[2]:.3f}<br>"
                    "Median non-G-CIMP: %{customdata[3]:.3f}<br>"
                    "Difference: %{x:.3f}<br>"
                    "Raw p-value: %{customdata[4]:.3e}<br>"
                    "Adjusted p-value: %{customdata[5]:.3e}<extra></extra>"
                ),
            )
        )

    if plot_df[diff_col].min() < 0 < plot_df[diff_col].max():
        fig.add_vline(x=0, line_dash="dash", line_width=1, line_color="gray")

    fig.update_layout(
        title="Top differential C8/C6 signature scores",
        autosize=True,
        height=max(780, 34 * len(plot_df) + 190),
        margin={"l": 560, "r": 170, "t": 90, "b": 95},
        xaxis={"title": "Median score difference: G-CIMP minus non-G-CIMP", "zeroline": True},
        yaxis={
            "title": "Signature",
            "automargin": True,
            "categoryorder": "array",
            "categoryarray": plot_df["signature_display"].tolist(),
        },
        legend={
            "title": "MSigDB collection",
            "orientation": "v",
            "x": 1.02,
            "xanchor": "left",
            "y": 1.0,
            "yanchor": "top",
        },
        bargap=0.22,
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"responsive": True, "displaylogo": False, "scrollZoom": True},
    )

    available_collections = set(plot_df[collection_col].astype(str))
    if "C8" not in available_collections or "C6" not in available_collections:
        st.info(
            "The current top-20 ranking contains only one visible MSigDB collection. "
            "This can happen when the strongest adjusted p-values belong mostly to one collection. "
            "The full table below still contains all loaded signatures."
        )

    return True


def get_top_signature_row(signature_tests: pd.DataFrame) -> pd.Series | None:
    if signature_tests.empty:
        return None

    signature_col = find_first_existing_column(signature_tests, ["Signature", "signature", "signature_name"])
    if signature_col is None:
        return None

    adj_col = find_first_existing_column(signature_tests, ["adj_p_value_BH", "adjusted_p_value", "adj_pvalue", "p_adj", "padj", "FDR"])
    p_col = find_first_existing_column(signature_tests, ["p_value", "p-value", "pvalue", "p"])

    df = signature_tests.copy()
    sort_cols = []
    if adj_col is not None:
        df[adj_col] = make_numeric(df[adj_col])
        sort_cols.append(adj_col)
    if p_col is not None:
        df[p_col] = make_numeric(df[p_col])
        sort_cols.append(p_col)

    if sort_cols:
        df = df.sort_values(sort_cols, ascending=True)

    if df.empty:
        return None
    return df.iloc[0]


def build_signature_results_table(signature_tests: pd.DataFrame) -> pd.DataFrame:
    if signature_tests.empty:
        return pd.DataFrame()

    preferred_columns = [
        "Signature",
        "median_G_CIMP",
        "median_non_G_CIMP",
        "difference_G_CIMP_minus_non_G_CIMP",
        "p_value",
        "adj_p_value_BH",
        "Collection",
        "Genes_used",
        "Heatmap_genes_in_signature",
        "n_heatmap_genes",
    ]

    available = [col for col in preferred_columns if col in signature_tests.columns]
    remaining = [col for col in signature_tests.columns if col not in available]
    display_df = signature_tests[available + remaining].copy()

    sort_cols = [col for col in ["adj_p_value_BH", "p_value"] if col in display_df.columns]
    for col in sort_cols:
        display_df[col] = make_numeric(display_df[col])
    if sort_cols:
        display_df = display_df.sort_values(sort_cols, ascending=True)

    return display_df.reset_index(drop=True)


def show_deusto_logo(width: int = 170):
    if DEUSTO_LOGO.exists():
        st.image(str(DEUSTO_LOGO), width=width)


def get_group_summary(km_summary: pd.DataFrame, variable_name: str) -> pd.DataFrame:
    if km_summary.empty or "Variable" not in km_summary.columns:
        return pd.DataFrame()

    return km_summary[km_summary["Variable"] == variable_name].copy()


def get_logrank_results(logrank: pd.DataFrame, variable_name: str) -> pd.DataFrame:
    if logrank.empty or "Variable" not in logrank.columns:
        return pd.DataFrame()

    return logrank[logrank["Variable"] == variable_name].copy()


def get_manual_global_logrank_p_value(variable_name: str) -> float | None:
    """Global log-rank p-values from the final Colab survival workflow."""
    manual_values = {
        "therapy_top3": 2.3434088881347884e-70,
        "IDH1_KM_group": 0.00032254109282634733,
    }
    return manual_values.get(variable_name)


def get_manual_pairwise_logrank_results(variable_name: str) -> pd.DataFrame:
    """Pairwise log-rank results restricted to the groups displayed in the Kaplan-Meier figures."""
    if variable_name == "therapy_top3":
        return pd.DataFrame(
            [
                {
                    "Variable": "therapy_top3",
                    "Comparison": "TMZ Chemoradiation, TMZ Chemo vs Standard Radiation, TMZ Chemo",
                    "p_value": 0.0009,
                    "Interpretation": "Significant pairwise difference",
                },
                {
                    "Variable": "therapy_top3",
                    "Comparison": "TMZ Chemoradiation, TMZ Chemo vs Unspecified Radiation",
                    "p_value": 0.0000,
                    "Interpretation": "Significant pairwise difference",
                },
                {
                    "Variable": "therapy_top3",
                    "Comparison": "Standard Radiation, TMZ Chemo vs Unspecified Radiation",
                    "p_value": 0.0000,
                    "Interpretation": "Significant pairwise difference",
                },
            ]
        )

    if variable_name == "IDH1_KM_group":
        return pd.DataFrame(
            [
                {
                    "Variable": "IDH1_KM_group",
                    "Comparison": "WT vs R132H",
                    "p_value": 0.0001,
                    "Interpretation": "Significant pairwise difference",
                },
                {
                    "Variable": "IDH1_KM_group",
                    "Comparison": "WT vs Unknown",
                    "p_value": 0.2180,
                    "Interpretation": "Not significant",
                },
                {
                    "Variable": "IDH1_KM_group",
                    "Comparison": "R132H vs Unknown",
                    "p_value": 0.0000,
                    "Interpretation": "Significant pairwise difference; Unknown reflects missing mutation information",
                },
            ]
        )

    return pd.DataFrame()


def get_display_logrank_results(logrank: pd.DataFrame, variable_name: str) -> pd.DataFrame:
    manual_results = get_manual_pairwise_logrank_results(variable_name)
    if not manual_results.empty:
        display_df = manual_results.copy()
        display_df["Formatted p-value"] = display_df["p_value"].apply(format_p_value)
        return display_df

    return get_logrank_results(logrank, variable_name)


def get_main_logrank_value(logrank: pd.DataFrame, variable_name: str) -> str:
    manual_global_p = get_manual_global_logrank_p_value(variable_name)
    if manual_global_p is not None:
        return format_p_value(manual_global_p)

    results = get_logrank_results(logrank, variable_name)

    if results.empty or "p_value" not in results.columns:
        return "Not available"

    if "Comparison" in results.columns:
        global_result = results[results["Comparison"].astype(str).str.lower() == "global"]
        if not global_result.empty:
            return format_p_value(global_result["p_value"].iloc[0])

    return format_p_value(results["p_value"].iloc[0])


def standardize_cox_table(cox_df: pd.DataFrame) -> pd.DataFrame:
    if cox_df.empty:
        return pd.DataFrame()

    df = cox_df.copy()

    unnamed_cols = [col for col in df.columns if str(col).startswith("Unnamed")]
    for col in unnamed_cols:
        df = df.rename(columns={col: "Variable"})

    if "covariate" in df.columns and "Variable" not in df.columns:
        df = df.rename(columns={"covariate": "Variable"})

    if "index" in df.columns and "Variable" not in df.columns:
        df = df.rename(columns={"index": "Variable"})

    if "Hazard Ratio (HR)" not in df.columns:
        for candidate in ["exp(coef)", "HR", "hazard_ratio"]:
            if candidate in df.columns:
                df = df.rename(columns={candidate: "Hazard Ratio (HR)"})
                break

    if "p-value" not in df.columns:
        for candidate in ["p", "p_value", "p-value"]:
            if candidate in df.columns:
                df = df.rename(columns={candidate: "p-value"})
                break

    if "Variable" in df.columns:
        def cox_result_note(row: pd.Series) -> str:
            variable = str(row.get("Variable", "")).lower().replace("-", "_").replace(" ", "_")
            try:
                p_value = float(row.get("p-value", np.nan))
            except Exception:
                p_value = np.nan

            if "idh1" in variable and ("_wt" in variable or variable.endswith("wt") or "wild" in variable):
                if not np.isnan(p_value) and p_value >= 0.05:
                    return "Not significant"
            if "mgmt" in variable and "unknown" in variable:
                if not np.isnan(p_value) and p_value >= 0.05:
                    return "Not significant"
            if "idh1" in variable and "unknown" in variable:
                if not np.isnan(p_value) and p_value < 0.05:
                    return "Significant; Unknown mainly reflects missing IDH1 information"
                return "Unknown mainly reflects missing IDH1 information"
            if "other" in variable and "therapy" in variable:
                return "Less frequent therapy categories collapsed"
            return ""

        notes = df.apply(cox_result_note, axis=1)
        if notes.astype(str).str.len().gt(0).any():
            df["Result note"] = notes

    return df


def variable_specific_cox_note(variable: str) -> str:
    v = variable.lower()

    if "age" in v or "diagnosis" in v:
        return "Age-related effects should be interpreted as clinical prognostic associations, not as modifiable treatment effects."
    if "sex" in v:
        return "Sex is included as a demographic covariate and should be interpreted as a subgroup-level association."
    if "other" in v and "therapy" in v:
        return "Other therapy corresponds to less frequent treatment categories collapsed into a single group because they were not among the three main therapy groups displayed individually. Interpret this coefficient as a heterogeneous reference-type treatment category, not as one specific regimen."
    if "therapy" in v:
        return "Therapy-related coefficients are observational and may be influenced by indication, disease severity and treatment selection."
    if "idh" in v:
        return "IDH1 status is a molecular marker associated with biologically distinct glioma behaviour."
    if "mgmt" in v:
        return "MGMT status is clinically relevant because promoter methylation is associated with response to alkylating chemotherapy."
    if "mutation" in v or "burden" in v or "tmb" in v:
        return "Mutation burden is exploratory in this project and should not be interpreted as a validated prognostic assay."
    if "g-cimp" in v or "gcimp" in v:
        return "G-CIMP status reflects a molecular phenotype with relevant biological and prognostic implications."
    if "signature" in v:
        return "Signature scores are exploratory gene-set summaries and require external validation before clinical interpretation."

    return "The interpretation depends on the reference category and covariate coding used in the model."


def hr_interpretation_html(row: pd.Series, model_context: str) -> str:
    variable = str(row.get("Variable", "Selected covariate"))
    variable_lower = variable.lower().replace("-", "_").replace(" ", "_")

    try:
        hr = float(row.get("Hazard Ratio (HR)", np.nan))
    except Exception:
        hr = np.nan

    p_raw = row.get("p-value", np.nan)
    p_text = format_p_value(p_raw)

    try:
        p_value = float(p_raw)
    except Exception:
        p_value = np.nan

    is_idh1_wt = "idh1" in variable_lower and (
        "_wt" in variable_lower
        or variable_lower.endswith("wt")
        or "wild" in variable_lower
    )
    is_idh1_unknown = "idh1" in variable_lower and "unknown" in variable_lower
    is_mgmt_unknown = "mgmt" in variable_lower and "unknown" in variable_lower

    if (is_idh1_wt or is_mgmt_unknown) and not np.isnan(p_value) and p_value >= 0.05:
        specific_note = (
            "WT IDH1 does not show a statistically significant association in this model."
            if is_idh1_wt
            else "Unknown MGMT status does not show a statistically significant association in this model."
        )
        return (
            f"<b>Selected covariate:</b> {variable}<br>"
            f"<b>p-value:</b> {p_text}<br><br>"
            f"<b>Result:</b> {specific_note}<br><br>"
            "Because this selected result is not statistically significant, it should not be interpreted as evidence "
            "of a survival difference in the cohort. The row is kept in the Cox table for transparency, but the app "
            "does not provide a directional hazard interpretation for this non-significant covariate."
        )

    if np.isnan(hr):
        return "The selected row does not contain a valid hazard ratio."

    if hr > 1:
        direction = "higher estimated hazard of death"
        percent = (hr - 1) * 100
        magnitude = f"approximately {percent:.1f}% higher hazard"
    elif hr < 1:
        direction = "lower estimated hazard of death"
        percent = (1 - hr) * 100
        magnitude = f"approximately {percent:.1f}% lower hazard"
    else:
        direction = "no estimated change in hazard"
        magnitude = "no relative change in hazard"

    if not np.isnan(p_value):
        if p_value < 0.05:
            significance = (
                "The p-value is below 0.05, suggesting statistical evidence of an association "
                "within this model."
            )
        else:
            significance = (
                "The p-value is not below 0.05, so this result should not be interpreted as "
                "statistically significant in this model."
            )
    else:
        significance = "The p-value could not be interpreted numerically."

    note = variable_specific_cox_note(variable)

    if is_idh1_unknown:
        note = (
            "The IDH1 Unknown category should be interpreted mainly as missing or unavailable mutation information, "
            "not as a distinct biological subtype. A significant p-value for this row may reflect clinical or data-availability "
            "differences associated with missing IDH1 annotation. " + note
        )

    return (
        f"<b>Selected covariate:</b> {variable}<br>"
        f"<b>Hazard Ratio (HR):</b> {hr:.3f}<br><br>"
        f"In the {model_context}, this HR indicates a <b>{direction}</b> relative to the corresponding "
        f"reference category or per-unit increase, depending on how the covariate was encoded. "
        f"In approximate terms, this corresponds to <b>{magnitude}</b>.<br><br>"
        f"<b>Statistical interpretation:</b> p-value = {p_text}. {significance}<br><br>"
        f"<b>Clinical or methodological note:</b> {note}<br><br>"
        f"This interpretation is associative and model-based. It should not be read as causal evidence "
        f"or as an individual clinical prediction."
    )

def render_selectable_table(df: pd.DataFrame, key: str, height: int = 360) -> int | None:
    if df.empty:
        return None

    try:
        event = st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            height=height,
            on_select="rerun",
            selection_mode="single-row",
            key=key,
        )

        try:
            selected_rows = event.selection.rows
        except Exception:
            selected_rows = []

        if selected_rows:
            return selected_rows[0]

        return None

    except TypeError:
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            height=height,
        )

        options = list(range(len(df)))
        selected = st.selectbox(
            "Select row for interpretation",
            options=options,
            format_func=lambda i: str(df.iloc[i].get("Variable", f"Row {i + 1}")),
            key=f"{key}_fallback_selector",
        )
        return selected


def render_cox_results(cox_df: pd.DataFrame, title: str, model_context: str, key: str):
    cox_df = standardize_cox_table(cox_df)

    if cox_df.empty:
        st.warning(f"{title} were not found.")
        return

    st.markdown(f"### {title}")

    st.markdown(
        """
        <div class="method-box">
        The Cox proportional hazards model estimates the association between each covariate and the hazard of death.
        A hazard ratio above 1 indicates a higher estimated hazard, whereas a hazard ratio below 1 indicates a lower
        estimated hazard relative to the reference category or per-unit increase, depending on how the covariate was encoded.
        </div>
        """,
        unsafe_allow_html=True,
    )

    selected_index = render_selectable_table(cox_df, key=key, height=390)

    if selected_index is not None:
        selected_row = cox_df.iloc[selected_index]
        st.markdown("#### Interpretation of selected hazard ratio")
        st.markdown(
            f"""
            <div class="info-box">
            {hr_interpretation_html(selected_row, model_context)}
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.info("Select a row in the Cox table to display the interpretation of the corresponding hazard ratio.")


def render_variable_dictionary(clinical: pd.DataFrame):
    st.markdown("### Clinical and molecular variables")

    variable_table = pd.DataFrame(
        [
            {
                "Variable": info["display"],
                "Dataset column": var,
                "Type": info["type"],
                "Meaning": info["meaning"],
            }
            for var, info in CLINICAL_VARIABLE_DICTIONARY.items()
        ]
    )

    st.dataframe(variable_table, use_container_width=True, hide_index=True, height=400)

    display_to_column = {
        info["display"]: column
        for column, info in CLINICAL_VARIABLE_DICTIONARY.items()
    }

    selected_display = st.selectbox(
        "Select a variable to display its clinical or analytical meaning",
        list(display_to_column.keys()),
    )

    selected_column = display_to_column[selected_display]
    info = CLINICAL_VARIABLE_DICTIONARY[selected_column]

    st.markdown(
        f"""
        <div class="clinical-panel">
        <b>Variable:</b> {info["display"]}<br>
        <b>Dataset column:</b> {selected_column}<br>
        <b>Type:</b> {info["type"]}<br><br>
        <b>Meaning:</b> {info["meaning"]}<br><br>
        <b>Use in the application:</b> {info["use"]}<br><br>
        <b>Interpretation note:</b> {info["interpretation"]}
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not clinical.empty and selected_column in clinical.columns:
        st.markdown("#### Descriptive summary")

        if pd.api.types.is_numeric_dtype(clinical[selected_column]):
            summary = clinical[selected_column].describe().to_frame(name=info["display"])
            st.dataframe(summary, use_container_width=True)
        else:
            counts = (
                clinical[selected_column]
                .fillna("Missing")
                .astype(str)
                .value_counts()
                .reset_index()
            )
            counts.columns = [info["display"], "Count"]
            st.dataframe(counts.head(20), use_container_width=True, hide_index=True)
    else:
        st.info("This variable is described in the project dataset definition but was not found in the loaded clinical file.")


def render_correlation_interpretation(df: pd.DataFrame, selected_index: int | None, test_type: str):
    if selected_index is None or df.empty:
        st.info("Select a row to display a short interpretation of the statistical result.")
        return

    row = df.iloc[selected_index]
    variable = row.get("Variable", "selected variable")
    p_value = row.get("p-value", np.nan)

    if test_type == "spearman":
        rho = row.get("Spearman rho", np.nan)
        direction = row.get("Direction", "Not available")
        interpretation = row.get("Interpretation", "Not available")
        n = row.get("N", "Not available")

        st.markdown(
            f"""
            <div class="info-box">
            <b>Selected variable:</b> {variable}<br>
            <b>N:</b> {n}<br>
            <b>Spearman rho:</b> {rho}<br>
            <b>p-value:</b> {format_p_value(p_value)}<br>
            <b>Direction:</b> {direction}<br>
            <b>Interpretation:</b> {interpretation}<br><br>
            Spearman correlation evaluates whether mutation burden and the selected numerical variable tend to move
            together in a monotonic way. A positive rho means that higher values of the variable tend to be associated
            with higher mutation burden. A negative rho means that higher values of the variable tend to be associated
            with lower mutation burden. The interpretation column summarizes the strength of the association.
            </div>
            """,
            unsafe_allow_html=True,
        )

    elif test_type == "kruskal":
        h_stat = row.get("Kruskal-Wallis H", np.nan)
        eps = row.get("Epsilon squared", np.nan)
        n = row.get("N", "Not available")
        groups = row.get("Groups tested", "Not available")
        interpretation = row.get("Interpretation", "Not available")

        st.markdown(
            f"""
            <div class="info-box">
            <b>Selected grouping variable:</b> {variable}<br>
            <b>N:</b> {n}<br>
            <b>Groups tested:</b> {groups}<br>
            <b>Kruskal-Wallis H:</b> {h_stat}<br>
            <b>p-value:</b> {format_p_value(p_value)}<br>
            <b>Epsilon squared:</b> {eps}<br>
            <b>Interpretation:</b> {interpretation}<br><br>
            The Kruskal-Wallis test evaluates whether mutation burden differs across the categories of the selected
            variable. The H statistic reflects the separation between ranked group distributions. Epsilon squared is
            the effect size: values closer to 0 indicate a very small group effect, whereas higher values indicate that
            the grouping variable explains a larger proportion of the variability in mutation burden ranks.
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_footer():
    st.markdown(
        """
        <div class="footer-note">
        Final Degree Project · Matilde Gutiérrez Agüero · University of Deusto ·
        Exploratory biomedical visualization tool based on open-access, de-identified research data.
        </div>
        """,
        unsafe_allow_html=True,
    )


def sidebar_navigation():
    if DEUSTO_LOGO.exists():
        st.sidebar.image(str(DEUSTO_LOGO), width=145)

    st.sidebar.markdown("## GBM Survival Explorer")
    st.sidebar.caption("Clinical research visualization prototype")

    page = st.sidebar.radio(
        "Navigation",
        [
            "Home",
            "Dataset and cohort",
            "Survival analysis",
            "Genomic analysis",
            "Methodological notes",
        ],
    )

    st.sidebar.markdown("---")
    st.sidebar.markdown(
        """
        **Intended use**

        Exploratory research-support and educational visualization.  
        Not intended for diagnosis, treatment selection or individual clinical decision-making.
        """
    )

    return page


def home_page(data: dict):
    survival = data["survival"]

    st.markdown(
        '<div class="institution-label">Final Degree Project · University of Deusto</div>',
        unsafe_allow_html=True,
    )
    st.markdown(f'<div class="hero-title">{APP_TITLE}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="hero-subtitle">{APP_SUBTITLE}</div>', unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Clinical cohort", survival.shape[0] if not survival.empty else "NA")

    with col2:
        if not survival.empty and "event" in survival.columns:
            events = int(pd.to_numeric(survival["event"], errors="coerce").sum())
            st.metric("Observed events", events)
        else:
            st.metric("Observed events", "NA")

    with col3:
        if not survival.empty and "Overall Survival (Months)" in survival.columns:
            median_os = pd.to_numeric(survival["Overall Survival (Months)"], errors="coerce").median()
            st.metric("Median OS", f"{median_os:.1f} months")
        else:
            st.metric("Median OS", "NA")

    with col4:
        st.metric("Primary endpoint", "Overall survival")

    st.markdown(
        """
        <div class="section-card">
        <h3>Clinical research context</h3>
        This application presents the interactive visualization component of a Final Degree Project focused on
        survival and risk modelling in glioblastoma. It integrates clinical variables, molecular markers and
        genomic exploratory analyses into a structured interface designed to support interpretation of cohort-level
        survival patterns and biological associations.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="section-card">
        <h3>Biomedical context</h3>
        Glioblastoma is an aggressive primary brain tumour characterized by poor prognosis and substantial molecular
        heterogeneity. In this setting, survival analysis and genomic exploratory tools can help researchers inspect
        how clinical factors, molecular markers and transcriptomic programmes relate to overall survival patterns.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="section-card">
        <h3>Stakeholders</h3>
        The tool is intended for biomedical researchers, clinical research teams, bioinformaticians, data analysts
        and students working with glioblastoma or survival data. It is designed as a research-support and educational
        interface, not as a clinical prediction system.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="warning-box">
        <b>Data protection and intended use.</b><br>
        The application uses open-access, de-identified research data. It does not process identifiable patient
        information and must not be used for diagnosis, treatment recommendation or individual clinical decision-making.
        </div>
        """,
        unsafe_allow_html=True,
    )

    workflow = pd.DataFrame(
        {
            "Analytical stage": [
                "Clinical data preprocessing",
                "Clinical survival analysis",
                "Adjusted Cox modelling",
                "Somatic mutation analysis",
                "Differential gene expression",
                "Cellular signature scoring",
                "Interactive visualization",
            ],
            "Purpose": [
                "Clean and harmonize clinical and molecular variables.",
                "Compare overall survival curves across patient subgroups.",
                "Estimate adjusted hazard ratios for selected prognostic variables.",
                "Explore recorded mutation status, mutation burden and recurrently mutated genes.",
                "Identify transcriptomic differences between G-CIMP and non-G-CIMP tumours.",
                "Translate gene-level findings into broader MSigDB-derived expression programmes.",
                "Present validated analytical outputs in a structured web interface.",
            ],
        }
    )

    st.markdown("### Project analytical workflow")
    st.dataframe(workflow, use_container_width=True, hide_index=True)

    st.markdown(
        """
        <div class="section-card">
        <b>Author:</b> Matilde Gutiérrez Agüero<br>
        <b>Institution:</b> University of Deusto<br>
        <b>Project:</b> Analysis and implementation of survival and risk models in glioblastoma patients with an interactive visualization application.
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_footer()


def dataset_page(data: dict):
    survival = data["survival"]
    clinical = data["clinical"]

    st.title("Dataset and cohort")

    st.markdown(
        """
        <div class="section-card">
        <h3>Data source and cohort overview</h3>
        The application is based on publicly available glioblastoma data from TCGA/cBioPortal. This section focuses
        on the cleaned clinical and molecular variables used as the basis for the survival analysis. Genomic-derived
        variables are presented separately within the genomic analysis module.
        <br><br>
        <b>Direct data link:</b>
        <a href="https://www.cbioportal.org/study/clinicalData?id=gbm_tcga_pub2013" target="_blank">
        TCGA Glioblastoma clinical data in cBioPortal
        </a>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if survival.empty:
        st.error("The main survival dataset could not be loaded. Check the data folder.")
        return

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Patients", survival.shape[0])

    with col2:
        st.metric("Variables in app dataset", survival.shape[1])

    with col3:
        if "event" in survival.columns:
            events = int(pd.to_numeric(survival["event"], errors="coerce").sum())
            st.metric("Observed events", events)

    with col4:
        if "event" in survival.columns:
            censored = int((pd.to_numeric(survival["event"], errors="coerce") == 0).sum())
            st.metric("Censored observations", censored)

    st.markdown("### Overall survival of the cohort")

    shown = show_png(
        FIGURES_DIR / "dataset" / "km_overall_survival.png",
        "Kaplan-Meier curve for the complete cohort.",
    )

    if not shown:
        st.info("Overall survival Kaplan-Meier figure was not found in figures/dataset/km_overall_survival.png.")

    st.markdown(
        """
        <div class="info-box">
        The overall Kaplan-Meier curve provides the baseline survival profile of the cohort before stratifying
        patients by clinical, molecular or genomic variables.
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_variable_dictionary(clinical)

    st.markdown("### Cleaned clinical and molecular dataset preview")

    st.markdown(
        """
        <div class="info-box">
        The preview below is limited to the 13 cleaned clinical and molecular variables described in the dataset
        preparation stage. Genomic-derived variables such as mutation burden, expression scores or signature scores
        are intentionally excluded from this preview.
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not clinical.empty:
        available_clinical_columns = [col for col in CLINICAL_COLUMNS if col in clinical.columns]

        missing_columns = [col for col in CLINICAL_COLUMNS if col not in clinical.columns]

        with st.expander("Preview cleaned clinical and molecular dataset"):
            st.dataframe(
                clinical[available_clinical_columns].head(30),
                use_container_width=True,
                hide_index=True,
            )

        if missing_columns:
            st.info(
                "Some defined clinical variables were not found in the loaded file: "
                + ", ".join(missing_columns)
            )
    else:
        st.info("The cleaned clinical dataset file was not found.")

    render_footer()


def survival_analysis_page(data: dict):
    st.title("Survival analysis")

    survival = data["survival"]
    km_summary = data["km_summary"]
    logrank = data["logrank"]
    clinical_cox = standardize_cox_table(data["clinical_cox"])

    st.markdown(
        """
        <div class="section-card">
        <h3>Clinical and molecular survival analysis</h3>
        This section presents the core survival analysis of the project. Kaplan-Meier curves are used for unadjusted
        subgroup comparisons, while the Cox proportional hazards model provides adjusted hazard ratio estimates.
        </div>
        """,
        unsafe_allow_html=True,
    )

    if survival.empty:
        st.error("The survival dataset could not be loaded.")
        return

    clinical_variables = {
        "Sex": {
            "column": "Sex",
            "image": FIGURES_DIR / "survival_clinical" / "km_sex.png",
            "description": "Comparison of survival curves between female and male patients.",
        },
        "Age group": {
            "column": "AgeGroup",
            "image": FIGURES_DIR / "survival_clinical" / "km_agegroup.png",
            "description": "Patients were divided into <60 and ≥60 years to explore age-related survival patterns.",
        },
        "Therapy group": {
            "column": "therapy_top3",
            "image": FIGURES_DIR / "survival_clinical" / "km_therapy_top3.png",
            "description": "Only the most frequent therapy categories are displayed individually to avoid unstable curves from very small groups.",
        },
        "IDH1 mutation status": {
            "column": "IDH1_KM_group",
            "image": FIGURES_DIR / "survival_clinical" / "km_idh1_mutation_subtypes.png",
            "description": "Rare singleton IDH1 subtypes are not interpreted as independent survival groups.",
        },
        "MGMT status": {
            "column": "MGMT Status",
            "image": FIGURES_DIR / "survival_clinical" / "km_mgmt_status.png",
            "description": "Comparison of survival patterns according to MGMT promoter methylation status.",
        },
    }

    km_tab, cox_tab = st.tabs(
        [
            "Kaplan-Meier subgroup analysis",
            "Adjusted Cox proportional hazards model",
        ]
    )

    with km_tab:
        selected_variable = st.selectbox(
            "Select clinical or molecular subgroup",
            list(clinical_variables.keys()),
        )

        selected = clinical_variables[selected_variable]
        variable_col = selected["column"]

        st.markdown(
            f"""
            <div class="info-box">
            <b>Selected analysis:</b> {selected_variable}<br>
            {selected["description"]}
            </div>
            """,
            unsafe_allow_html=True,
        )

        col1, col2 = st.columns([1, 1])

        with col1:
            st.metric("Log-rank p-value", get_main_logrank_value(logrank, variable_col))

        with col2:
            if variable_col == "therapy_top3":
                st.metric("Grouping note", "Frequent therapy groups")
            elif variable_col == "IDH1_KM_group":
                st.metric("Grouping note", "Rare subtypes excluded")
            else:
                st.metric("Comparison type", "Unadjusted survival comparison")

        shown = show_png(
            selected["image"],
            f"Kaplan-Meier curve: {selected_variable}",
        )

        if not shown:
            st.warning(f"Figure not found: {selected['image']}")

        summary = get_group_summary(km_summary, variable_col)
        if not summary.empty:
            st.markdown("### Group-level survival summary")
            st.dataframe(summary, use_container_width=True, hide_index=True)

        logrank_results = get_display_logrank_results(logrank, variable_col)
        if not logrank_results.empty:
            with st.expander("Detailed log-rank test results"):
                if variable_col in ["therapy_top3", "IDH1_KM_group"]:
                    st.markdown(
                        "These pairwise log-rank results are restricted to the groups displayed in the Kaplan-Meier figure."
                    )
                st.dataframe(logrank_results, use_container_width=True, hide_index=True)

        st.markdown(
            """
            <div class="warning-box">
            Kaplan-Meier curves represent unadjusted survival comparisons. They are useful for visualizing differences
            between groups, but they do not control for other prognostic factors.
            </div>
            """,
            unsafe_allow_html=True,
        )

    with cox_tab:
        render_cox_results(
            clinical_cox,
            title="Clinical and molecular Cox model results",
            model_context="clinical and molecular Cox model",
            key="clinical_cox_table",
        )

    render_footer()


def mutation_data_section(data: dict):
    mutation_cox = standardize_cox_table(data["mutation_cox"])
    top_mutated_genes = data["top_mutated_genes"]
    mutation_correlation = get_colab_spearman_results()
    mutation_group_tests = get_colab_kruskal_results()

    st.subheader("Somatic mutation analysis")

    st.markdown(
        """
        <div class="section-card">
        This subsection summarizes the mutation data analysis performed in the analytical workflow. Mutation burden was
        defined as the number of recorded mutated genes per patient. The results shown here correspond to the same
        Spearman correlation and Kruskal-Wallis tables generated in the Colab mutation analysis.
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_survival, tab_correlation, tab_ranking, tab_cox = st.tabs(
        [
            "Mutation-derived survival curves",
            "Mutation burden associations",
            "Recurrently mutated genes",
            "Mutation-adjusted Cox model",
        ]
    )

    with tab_survival:
        image_options = {
            "Recorded mutation status": FIGURES_DIR / "survival_genomic" / "km_recorded_mutation_status.png",
            "Mutation burden group": FIGURES_DIR / "survival_genomic" / "km_mutation_burden.png",
        }

        selected = st.selectbox(
            "Select mutation-derived survival comparison",
            list(image_options.keys()),
        )

        shown = show_png(image_options[selected], f"Kaplan-Meier curve: {selected}")

        if not shown:
            st.warning(f"Figure not found: {image_options[selected]}")

        if selected == "Mutation burden group":
            st.markdown(
                """
                <div class="info-box">
                <b>Mutation burden cohort note.</b><br>
                This Kaplan-Meier curve only includes the <b>255 patients with recorded mutation status = Yes</b>.
                Patients without recorded mutation information are not used to define the mutation burden groups.
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown(
            """
            <div class="warning-box">
            Mutation burden is treated as an exploratory genomic descriptor in this project. It should not be interpreted
            as a clinically validated tumour mutational burden assay or as an independent biomarker.
            </div>
            """,
            unsafe_allow_html=True,
        )

    with tab_correlation:
        st.markdown(
            """
            <div class="section-card">
            <h3>Mutation burden association analysis</h3>
            This section does not show survival curves. It shows whether mutation burden is associated with other
            clinical or molecular variables in the profiled mutation dataset.
            <br><br>
            <b>Spearman correlation</b> was used for numerical variables. It evaluates whether mutation burden tends
            to increase or decrease as another numerical variable increases. The coefficient is called rho. Values close
            to 0 indicate almost no monotonic association, while values farther from 0 indicate stronger association.
            <br><br>
            <b>Kruskal-Wallis tests</b> were used for categorical variables. They evaluate whether mutation burden is
            distributed differently across groups, for example across IDH1 mutation categories or MGMT status groups.
            The H statistic reflects group separation based on ranks, and epsilon squared estimates the size of the
            group effect.
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("### Spearman correlation between mutation burden and numerical variables")
        st.markdown(
            """
            <div class="info-box">
            The first Spearman result is labelled as a <b>weak association</b> because the strength is defined by the
            absolute rho value. Diagnosis Age has rho = 0.276: the p-value is significant, but the magnitude of the
            monotonic association remains weak rather than moderate or strong.
            </div>
            """,
            unsafe_allow_html=True,
        )
        selected_index = render_selectable_table(
            mutation_correlation,
            key="mutation_spearman_table",
            height=220,
        )
        render_correlation_interpretation(mutation_correlation, selected_index, "spearman")

        st.markdown("### Kruskal-Wallis tests for mutation burden across categorical groups")
        st.markdown(
            """
            <div class="info-box">
            For <b>IDH1 Mutation</b>, the table keeps the Unknown category and reports the full cohort size
            (<b>N = 541</b>) so that all patients are represented in the categorical comparison.
            </div>
            """,
            unsafe_allow_html=True,
        )
        selected_index = render_selectable_table(
            mutation_group_tests,
            key="mutation_kruskal_table",
            height=300,
        )
        render_correlation_interpretation(mutation_group_tests, selected_index, "kruskal")

    with tab_ranking:
        st.markdown(
            """
            <div class="info-box">
            The recurrent mutation profile summarizes which genes are most frequently recorded as mutated in the cohort.
            This provides a descriptive overview of mutation recurrence and helps contextualize mutation burden results.
            </div>
            """,
            unsafe_allow_html=True,
        )

        shown = show_png(
            FIGURES_DIR / "survival_genomic" / "top_mutated_genes.png",
            "Top recurrently mutated genes.",
        )

        if not shown and not top_mutated_genes.empty:
            st.dataframe(top_mutated_genes.head(30), use_container_width=True, hide_index=True)

    with tab_cox:
        st.markdown(
            """
            <div class="info-box">
            <b>Therapy coding note.</b><br>
            In this mutation-adjusted Cox model, <b>Other therapy</b> corresponds to less frequent treatment categories
            collapsed into a single group. It is not one specific treatment regimen. The main therapy groups shown
            separately are TMZ Chemoradiation/TMZ Chemo, Standard Radiation/TMZ Chemo and Unspecified Radiation.
            </div>
            """,
            unsafe_allow_html=True,
        )
        render_cox_results(
            mutation_cox,
            title="Mutation-related Cox model results",
            model_context="mutation-related Cox model",
            key="mutation_cox_table",
        )



def render_de_column_dictionary(de_results: pd.DataFrame):
    st.markdown("### Explanation of table columns")

    available_columns = []
    if not de_results.empty:
        available_columns = list(de_results.columns)

    rows = []
    for column in available_columns:
        if column in DE_COLUMN_DICTIONARY:
            info = DE_COLUMN_DICTIONARY[column]
            rows.append(
                {
                    "Column in the table": column,
                    "Displayed meaning": info["display"],
                    "What it represents": info["meaning"],
                    "How to interpret it": info["interpretation"],
                }
            )

    if rows:
        st.dataframe(
            pd.DataFrame(rows),
            use_container_width=True,
            hide_index=True,
            height=min(430, 95 + 58 * len(rows)),
        )
    else:
        st.info(
            "The loaded differential expression table does not contain the standard column names expected by the app. "
            "The table is still shown below, but the automatic column dictionary could not be generated."
        )


def gene_expression_section(data: dict):
    de_results = data["de_results"]
    threshold_summary = data["threshold_summary"]

    st.subheader("Differential gene expression analysis")

    st.markdown(
        """
        <div class="section-card">
        This subsection presents the transcriptomic comparison between G-CIMP and non-G-CIMP tumours. The objective
        is to identify genes whose expression differs between these molecular groups and to visualize whether the
        selected genes show coherent expression patterns across the cohort.
        </div>
        """,
        unsafe_allow_html=True,
    )

    volcano_tab, heatmap_tab, table_tab = st.tabs(
        [
            "Volcano plot: effect size and significance",
            "Heatmap: top differentially expressed genes",
            "Differential expression results table",
        ]
    )

    with volcano_tab:
        st.markdown(
            """
            <div class="info-box">
            The volcano plot combines two dimensions of differential expression. The x-axis represents log2 fold change,
            which indicates the direction and magnitude of expression difference between G-CIMP and non-G-CIMP tumours.
            The y-axis represents -log10 of the adjusted p-value, so genes higher in the plot have stronger statistical
            evidence after multiple-testing correction. Genes on the right are more expressed in G-CIMP, whereas genes
            on the left are more expressed in non-G-CIMP.
            </div>
            """,
            unsafe_allow_html=True,
        )

        shown_plotly = render_interactive_volcano_plot(data["volcano"])

        if not shown_plotly:
            shown_png = show_png(
                FIGURES_DIR / "gene_expression" / "volcano_plot_gcimp.png",
                "Volcano plot: G-CIMP vs non-G-CIMP.",
            )
            if not shown_png:
                st.warning("Volcano plot data or figure was not found.")

    with heatmap_tab:
        st.markdown(
            """
            <div class="info-box">
            The heatmap displays standardized expression values for the top differentially expressed genes. Each row
            corresponds to a gene and each column corresponds to a patient or sample. Higher standardized values indicate
            relatively higher expression of that gene in that sample, while lower standardized values indicate relatively
            lower expression.
            </div>
            """,
            unsafe_allow_html=True,
        )

        shown = show_png(
            FIGURES_DIR / "gene_expression" / "heatmap_top20_gcimp.png",
            "Heatmap of the top 20 differentially expressed genes.",
        )

        if not shown:
            st.warning("Heatmap image was not found.")

    with table_tab:
        st.markdown(
            """
            <div class="method-box">
            <h3>How to read the differential expression table</h3>
            The table summarizes the comparison between <b>G-CIMP</b> and <b>non-G-CIMP</b> tumours at gene level.
            Each row is one gene. The fold-change columns describe the size and direction of the expression difference,
            while the p-value columns describe the statistical evidence for that difference.
            <br><br>
            The most important interpretation rule is: <b>positive log2 fold change means higher expression in G-CIMP</b>,
            whereas <b>negative log2 fold change means higher expression in non-G-CIMP</b>. The adjusted p-value should be
            prioritized over the raw p-value because thousands of genes are tested at the same time.
            <br><br>
            The label <b>NS</b>, when present, means <b>not significant</b> according to the thresholds used in the analysis.
            It does not mean that the gene has no biological role; it only means that this dataset and this comparison did
            not provide enough statistical evidence under the selected criteria.
            </div>
            """,
            unsafe_allow_html=True,
        )

        render_de_column_dictionary(de_results)

        if not threshold_summary.empty:
            st.markdown("### Differential expression threshold summary")
            st.dataframe(threshold_summary, use_container_width=True, hide_index=True)

        if not de_results.empty:
            st.markdown("### Gene-level differential expression results")
            st.dataframe(de_results.head(60), use_container_width=True, hide_index=True)
        else:
            st.warning("Differential expression table was not found.")


def cellular_signatures_section(data: dict):
    signature_tests = data["signature_tests"]
    signature_summary = data["signature_km_summary"]
    gene_annotation = data["gene_annotation"]
    cluster_summary = data["cluster_signature_summary"]
    candidate_signatures = data["candidate_signatures"]

    st.subheader("Cellular and oncogenic signature analysis")

    st.markdown(
        """
        <div class="section-card">
        Cellular signature analysis extends the gene expression analysis from individual genes to predefined gene sets.
        In this project, MSigDB C8 cell-type signatures and C6 oncogenic signatures were used to assess whether the
        differential expression results overlapped with broader biological expression programmes.
        <br><br>
        <b>MSigDB collections:</b>
        <a href="https://www.gsea-msigdb.org/gsea/msigdb/collections.jsp" target="_blank">
        Molecular Signatures Database collections
        </a>
        </div>
        """,
        unsafe_allow_html=True,
    )

    top_tab, scoring_tab, survival_tab, annotation_tab = st.tabs(
        [
            "Differential signature ranking",
            "How signature scores were calculated",
            "Signature-based survival analysis",
            "Gene-signature annotation",
        ]
    )

    with top_tab:
        st.markdown(
            """
            <div class="info-box">
            Candidate C8/C6 signatures were compared between <b>G-CIMP</b> and <b>non-G-CIMP</b> tumours using the
            Mann-Whitney U test. The final ranking is ordered by Benjamini-Hochberg adjusted p-value, matching the
            Colab workflow used to generate the validated table.
            <br><br>
            <b>Patients used for the signature comparison:</b> non-G-CIMP = 142; G-CIMP = 8.
            The bar value represents <b>median G-CIMP score minus median non-G-CIMP score</b>. Negative values indicate
            higher median signature score in non-G-CIMP tumours, while positive values indicate higher median score
            in G-CIMP tumours.
            </div>
            """,
            unsafe_allow_html=True,
        )

        shown_plotly = render_interactive_signature_ranking(signature_tests)

        if not shown_plotly:
            shown_png = show_png(
                FIGURES_DIR / "cellular_signatures" / "top_signatures.png",
                "Top differential C8/C6 signatures.",
            )
            if not shown_png:
                st.info("Top signatures data or figure was not found.")

        if not signature_tests.empty:
            st.markdown("### Top differential signature scores")
            signature_display_table = build_signature_results_table(signature_tests)
            st.dataframe(
                signature_display_table.head(20),
                use_container_width=True,
                hide_index=True,
                height=520,
            )

    with scoring_tab:
        st.markdown(
            """
            <div class="method-box">
            <h3>Signature score calculation</h3>
            A signature is a predefined list of genes representing a biological programme, cell-type context or oncogenic
            process. For each retained signature, a patient-level score was calculated by averaging the Z-scored
            expression values of the genes from that signature that were available in the filtered expression matrix.
            <br><br>
            Patients were not assigned to a signature as a categorical label. Instead, each patient received a numerical
            score for each candidate signature. A higher score indicates that the patient shows relatively higher
            expression of the genes belonging to that signature.
            <br><br>
            If some genes from a signature were not present in the filtered expression matrix, they were excluded from
            the score calculation. To avoid unstable scores, only signatures with at least five available genes were
            retained.
            </div>
            """,
            unsafe_allow_html=True,
        )

        if not candidate_signatures.empty:
            st.markdown("### Candidate signature table")
            st.dataframe(
                candidate_signatures.head(40),
                use_container_width=True,
                hide_index=True,
                height=520,
            )
        else:
            st.info("Candidate signature table was not found.")

    with survival_tab:
        top_signature_row = get_top_signature_row(signature_tests)

        if top_signature_row is not None:
            top_signature_name = str(top_signature_row.get("Signature", "Top ranked signature"))
            top_signature_collection = str(top_signature_row.get("Collection", "MSigDB"))
            top_difference = top_signature_row.get("difference_G_CIMP_minus_non_G_CIMP", np.nan)
            top_adj_p = top_signature_row.get("adj_p_value_BH", np.nan)
            top_median_gcimp = top_signature_row.get("median_G_CIMP", np.nan)
            top_median_nongcimp = top_signature_row.get("median_non_G_CIMP", np.nan)
            top_median_gcimp_text = format_number(top_median_gcimp, 3)
            top_median_nongcimp_text = format_number(top_median_nongcimp, 3)

            try:
                top_difference_float = float(top_difference)
                if top_difference_float < 0:
                    direction_text = "higher median score in non-G-CIMP tumours"
                elif top_difference_float > 0:
                    direction_text = "higher median score in G-CIMP tumours"
                else:
                    direction_text = "similar median scores in both groups"
            except Exception:
                direction_text = "a median score difference between molecular groups"

            st.markdown(
                f"""
                <div class="info-box">
                <b>Top signature score used for the Kaplan-Meier visualization:</b><br>
                {top_signature_name} <b>({top_signature_collection})</b>.
                <br><br>
                This signature was selected because it was the top-ranked differential signature score in the G-CIMP vs
                non-G-CIMP comparison. In the signature test table, its median score was {top_median_gcimp_text} in G-CIMP
                and {top_median_nongcimp_text} in non-G-CIMP, corresponding to {direction_text}.
                The adjusted p-value was {format_p_value(top_adj_p)}.
                <br><br>
                For the Kaplan-Meier curve, patients were divided into high and low signature-score groups using the
                median score as the cut-off. This survival visualization is exploratory and does not establish the
                signature as an independent prognostic biomarker.
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                """
                <div class="info-box">
                The top-ranked signature score was used for exploratory survival visualization. Patients were divided into
                high and low signature score groups using the median score as the cut-off. This Kaplan-Meier analysis is
                exploratory and does not establish the signature as an independent prognostic biomarker.
                </div>
                """,
                unsafe_allow_html=True,
            )

        shown = show_png(
            FIGURES_DIR / "cellular_signatures" / "km_top_signature.png",
            "Kaplan-Meier curve by top cellular signature score.",
        )

        if not shown:
            st.warning("Signature Kaplan-Meier figure was not found.")

        if not signature_summary.empty:
            st.markdown("### Signature survival summary")
            st.dataframe(signature_summary, use_container_width=True, hide_index=True)

        st.markdown(
            """
            <div class="warning-box">
            The signature selected for survival visualization was first identified because it differed between G-CIMP
            and non-G-CIMP tumours. Therefore, the survival separation may partly reflect underlying G-CIMP-related
            biology. The result should be interpreted as hypothesis-generating.
            </div>
            """,
            unsafe_allow_html=True,
        )

    with annotation_tab:
        st.markdown(
            """
            <div class="info-box">
            This section links the top heatmap genes to known MSigDB C8/C6 signatures. The purpose is to show how
            individual genes from the expression analysis connect to broader gene-set annotations.
            </div>
            """,
            unsafe_allow_html=True,
        )

        if not gene_annotation.empty:
            st.markdown("### Heatmap genes and MSigDB annotation")
            st.dataframe(gene_annotation, use_container_width=True, hide_index=True, height=420)

        if not cluster_summary.empty:
            st.markdown("### Dendrogram cluster signature summary")
            st.dataframe(cluster_summary, use_container_width=True, hide_index=True, height=320)


def genomic_analysis_page(data: dict):
    st.title("Genomic analysis")

    st.markdown(
        """
        <div class="section-card">
        <h3>Exploratory genomic extension</h3>
        This module extends the clinical survival analysis by incorporating mutation data, differential gene expression
        and MSigDB-derived cellular or oncogenic signatures. These analyses provide biological context and should be
        interpreted as exploratory.
        </div>
        """,
        unsafe_allow_html=True,
    )

    overview_tab, mutation_tab, expression_tab, signatures_tab = st.tabs(
        [
            "Genomic analysis overview",
            "Somatic mutation analysis",
            "Differential gene expression",
            "Cellular and oncogenic signatures",
        ]
    )

    with overview_tab:
        layers = pd.DataFrame(
            {
                "Genomic layer": [
                    "Somatic mutation data",
                    "Gene expression data",
                    "Cellular and oncogenic signatures",
                ],
                "Main outputs": [
                    "Mutation status, mutation burden, recurrently mutated genes and mutation-related survival curves.",
                    "Volcano plot, top differentially expressed genes and heatmap for G-CIMP vs non-G-CIMP tumours.",
                    "MSigDB C8/C6 signature scores, top differential signatures and signature-based survival visualization.",
                ],
                "Interpretation": [
                    "Explores whether mutation-derived variables are associated with survival or molecular features.",
                    "Identifies transcriptomic differences between molecularly relevant tumour groups.",
                    "Moves from individual genes to broader expression programmes.",
                ],
            }
        )

        st.dataframe(layers, use_container_width=True, hide_index=True)

        st.markdown(
            """
            <div class="warning-box">
            Genomic outputs are exploratory and hypothesis-generating. They should not be interpreted as validated
            clinical biomarkers without independent validation.
            </div>
            """,
            unsafe_allow_html=True,
        )

    with mutation_tab:
        mutation_data_section(data)

    with expression_tab:
        gene_expression_section(data)

    with signatures_tab:
        cellular_signatures_section(data)

    render_footer()


def methodological_notes_page():
    st.title("Methodological notes")

    st.markdown(
        """
        <div class="section-card">
        <h3>Purpose of this section</h3>
        This page summarizes key interpretation principles for users reviewing the outputs of the application. It is
        included to reduce the risk of overinterpretation of exploratory biomedical analyses.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        ### Interpretation principles

        - Kaplan-Meier curves represent unadjusted survival comparisons.
        - Log-rank tests assess whether survival curves differ statistically.
        - Cox models provide adjusted hazard ratio estimates, but do not prove causality.
        - Spearman correlation evaluates monotonic association and does not imply causation.
        - Kruskal-Wallis testing evaluates group differences in ranked distributions.
        - Mutation burden, gene expression and cellular signature results are exploratory.
        - Cellular signatures should be interpreted as gene-set-level expression programmes, not as direct proof of specific cell populations.
        - The tool is not intended for diagnosis, treatment selection or individual clinical decision-making.
        """
    )

    st.markdown(
        """
        <div class="warning-box">
        <b>Data protection note.</b><br>
        The application uses de-identified, open-access research data. No identifiable patient information is processed
        or stored by the application.
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_footer()


def main():

    data = load_data()

    if data["survival"].empty:
        st.error(
            "The main dataset could not be loaded. Check that the folder 'data' contains 02_survival_app_data.csv."
        )
        return

    page = sidebar_navigation()

    if page == "Home":
        home_page(data)

    elif page == "Dataset and cohort":
        dataset_page(data)

    elif page == "Survival analysis":
        survival_analysis_page(data)

    elif page == "Genomic analysis":
        genomic_analysis_page(data)

    elif page == "Methodological notes":
        methodological_notes_page()


if __name__ == "__main__":
    main()