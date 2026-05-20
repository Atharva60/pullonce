import time
from datetime import date, datetime

import pandas as pd
import streamlit as st

st.set_page_config(page_title="PullOnce", page_icon="🔁", layout="wide")

SOURCE_COLUMNS = {
    "Accertify Payments Data": [
        "Transaction ID", "Time", "Hierarchy ID", "Client ID", "Date", "Shipping Address", "Shipping Name", "Shipping Email",
        "Billing Address", "Billing Name", "Billing Email", "Amount", "Currency", "Payment Method", "Fraud Label",
    ],
    "Accertify Chargebacks Data": [
        "Transaction ID", "Time", "Hierarchy ID", "Client ID", "Date", "Processor", "Dispute Type", "Status",
        "Reason Code", "External Comment 1", "External Comment 2", "External Comment 3", "External Comment 4",
        "Reporting Group", "Won Loss Status",
    ],
    "InAuth Device Data": [
        "Transaction ID", "Time", "Hierarchy ID", "Client ID", "Browser", "User Agent", "OS", "OS Version", "Browser Version",
        "Font List", "GeneratedAt", "Device ID", "Cookie ID", "Session ID", "Plugins", "IPAddress",
    ],
    "Account Protection": [
        "Transaction ID", "Time", "Hierarchy ID", "Client ID", "Event ID", "Event Type", "Device ID", "UBA ID", "IPAddress",
        "Browser", "User Agent", "OS", "OS Version", "Browser Version",
    ],
    "UBA": [
        "Transaction ID", "Time", "Hierarchy ID", "Client ID", "UBA ID", "Session ID", "Key Paste Count", "Total Input Fields",
        "Sinuosity", "Track Distance", "Clicks Count", "Tab Count", "Backspace Count", "Time per page",
    ],
}

MANDATORY_COLUMNS = ["Transaction ID", "Time", "Hierarchy ID"]

CLIENTS = [
    "Grubhub",
    "Kroger",
    "Costco",
    "Walmart",
    "United Airlines",
    "Delta Airlines",
    "Target AU",
    "QVC",
    "Viator",
    "Dick's Sporting Goods",
    "REI",
    "Walgreens",
]
SOURCES = list(SOURCE_COLUMNS.keys())

def generate_seed_requests():
    """Create 100 realistic completed history entries for the demo registry."""
    rows = []
    source_cycle = list(SOURCE_COLUMNS.keys())
    client_pairs = [
        ["Grubhub", "Kroger"],
        ["Costco", "Walmart"],
        ["United Airlines", "Delta Airlines"],
        ["Target AU", "QVC"],
        ["Viator", "REI"],
        ["Dick's Sporting Goods", "Walgreens"],
        ["Walmart", "Target AU", "Costco"],
        ["Grubhub", "QVC", "Walgreens"],
        ["United Airlines", "Viator"],
        ["Kroger", "REI", "Dick's Sporting Goods"],
    ]

    for i in range(100):
        request_no = 1001 + i
        source = source_cycle[i % len(source_cycle)]
        clients = client_pairs[i % len(client_pairs)]
        columns = SOURCE_COLUMNS[source]
        # History entries have mandatory columns plus a rotating useful subset of optional fields.
        optional_columns = [col for col in columns if col not in MANDATORY_COLUMNS]
        extra_count = 4 + (i % min(6, max(len(optional_columns), 1)))
        selected_columns = MANDATORY_COLUMNS + optional_columns[:extra_count]
        month = 1 + (i % 12)
        start_day = 1 + (i % 10)
        end_day = min(start_day + 14 + (i % 10), 28)
        source_slug = slug(source) if 'slug' in globals() else source.lower().replace(' ', '_')
        client_slug = '_'.join(c.lower().replace(' ', '_').replace("'", '') for c in clients)
        rows.append(
            {
                "request_id": f"REQ-{request_no}",
                "clients": ",".join(clients),
                "source": source,
                "start_date": f"2026-{month:02d}-{start_day:02d}",
                "end_date": f"2026-{month:02d}-{end_day:02d}",
                "columns": ",".join(selected_columns),
                "status": "Completed",
                "output_path": f"/mapr/pullonce/{client_slug}/{source_slug}/REQ-{request_no}/",
                "created_at": f"2026-05-{1 + (i % 20):02d} {8 + (i % 10):02d}:{(i * 7) % 60:02d}",
            }
        )
    return rows

SEED_REQUESTS = generate_seed_requests()


CUSTOM_CSS = """
<style>
    .block-container {
        padding-top: 1.1rem;
        padding-bottom: 3rem;
        padding-left: 1.5rem;
        padding-right: 1.5rem;
        max-width: 100% !important;
        width: 100% !important;
    }

    .hero {
        position: relative;
        overflow: hidden;
        padding: 34px 38px;
        border-radius: 28px;
        background: radial-gradient(circle at top right, rgba(255, 75, 75, 0.35), transparent 28%),
                    linear-gradient(135deg, #0f172a 0%, #1e293b 55%, #111827 100%);
        color: white;
        box-shadow: 0 18px 45px rgba(15, 23, 42, 0.22);
        margin-bottom: 22px;
    }

    .hero-grid {
        display: grid;
        grid-template-columns: 1.25fr 0.75fr;
        gap: 28px;
        align-items: center;
    }

    .eyebrow {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 7px 12px;
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.12);
        color: #e5e7eb;
        font-size: 13px;
        font-weight: 700;
        margin-bottom: 14px;
    }

    .hero-title {
        font-size: 64px;
        line-height: 0.95;
        font-weight: 900;
        letter-spacing: -0.055em;
        color: #ffffff;
        margin: 0;
    }

    .hero-title span { color: #ff4b4b; }

    .hero-tagline {
        margin-top: 14px;
        max-width: 760px;
        color: #dbe4ef;
        font-size: 20px;
        line-height: 1.55;
        font-weight: 500;
    }

    .hero-card {
        border: 1px solid rgba(255, 255, 255, 0.18);
        background: rgba(255, 255, 255, 0.08);
        backdrop-filter: blur(8px);
        border-radius: 22px;
        padding: 22px;
    }

    .flow-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 10px 0;
        border-bottom: 1px solid rgba(255, 255, 255, 0.13);
        color: #eef2ff;
        font-weight: 650;
    }

    .flow-row:last-child { border-bottom: none; }

    .flow-pill {
        border-radius: 999px;
        padding: 4px 10px;
        background: rgba(255, 255, 255, 0.13);
        color: #cbd5e1;
        font-size: 12px;
    }

    .section-card {
        background: #ffffff;
        border: 1px solid #e8ecf2;
        border-radius: 24px;
        padding: 26px;
        box-shadow: 0 10px 32px rgba(15, 23, 42, 0.055);
        margin-top: 10px;
    }

    .section-title {
        font-size: 32px;
        font-weight: 850;
        letter-spacing: -0.04em;
        margin: 0 0 18px 0;
        color: #111827;
    }

    .result-card-success {
        border-radius: 22px;
        border: 1px solid #86efac;
        background: #f0fdf4;
        padding: 22px;
    }

    .result-card-warning {
        border-radius: 22px;
        border: 1px solid #facc15;
        background: #fefce8;
        padding: 22px;
    }

    .result-card-neutral {
        border-radius: 22px;
        border: 1px solid #cbd5e1;
        background: #f8fafc;
        padding: 22px;
    }

    .ai-card {
        border-radius: 22px;
        border: 1px solid #bfdbfe;
        background: linear-gradient(135deg, #eff6ff, #f8fafc);
        padding: 22px;
    }

    .path-box {
        display: inline-block;
        margin-top: 10px;
        border-radius: 12px;
        background: white;
        padding: 8px 12px;
        color: #038a2d;
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        font-size: 14px;
        border: 1px solid #e5e7eb;
    }

    .checkbox-box {
        border: 1px solid #e8ecf2;
        border-radius: 18px;
        padding: 16px 18px 8px 18px;
        background: #f8fafc;
        margin-bottom: 14px;
    }

    div[data-testid="stTabs"] button p {
        font-size: 16px;
        font-weight: 750;
    }

    .stButton > button {
        width: 100%;
        border-radius: 14px;
        height: 48px;
        font-weight: 750;
    }

    @media (max-width: 900px) {
        .hero-grid { grid-template-columns: 1fr; }
        .hero-title { font-size: 46px; }
    }
</style>
"""


def init_state():
    if "requests" not in st.session_state:
        st.session_state.requests = [dict(row) for row in SEED_REQUESTS]
    if "last_result" not in st.session_state:
        st.session_state.last_result = None


def parse_list(value):
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    if not value:
        return []
    return [item.strip() for item in str(value).split(",") if item.strip()]


def parse_columns(value):
    return parse_list(value)


def date_to_ts(value):
    if isinstance(value, date):
        return datetime(value.year, value.month, value.day).timestamp()
    return datetime.strptime(str(value), "%Y-%m-%d").timestamp()


def date_overlap(existing_start, existing_end, requested_start, requested_end):
    es, ee = date_to_ts(existing_start), date_to_ts(existing_end)
    rs, re = date_to_ts(requested_start), date_to_ts(requested_end)
    latest_start = max(es, rs)
    earliest_end = min(ee, re)
    if latest_start > earliest_end:
        return None
    return {
        "start": datetime.fromtimestamp(latest_start).strftime("%Y-%m-%d"),
        "end": datetime.fromtimestamp(earliest_end).strftime("%Y-%m-%d"),
        "overlap_days": int((earliest_end - latest_start) / 86400) + 1,
        "requested_days": int((re - rs) / 86400) + 1,
    }


def find_previous_matches(requests, clients, source, start_date, end_date, columns):
    """Previous pull logic for the hackathon demo.

    Rules:
    1. Source must match completely.
    2. At least one selected client must overlap with a previous entry.
    3. Date range and columns are not used for deciding whether the entry is useful.
    """
    requested_clients = set(clients)
    matches = []

    for req in requests:
        if req.get("status") != "Completed":
            continue
        if req.get("source") != source:
            continue

        existing_clients = set(parse_list(req.get("clients", req.get("client", ""))))
        client_overlap = sorted(existing_clients.intersection(requested_clients))

        if not client_overlap:
            continue

        client_score = len(client_overlap) / max(len(requested_clients), 1)
        breadth_score = min(len(existing_clients), 5) / 5
        # Demo AI score: source is exact by rule; score focuses on client overlap and reusable breadth.
        ai_score = round((0.75 * client_score + 0.25 * breadth_score) * 100, 1)

        matches.append(
            {
                **req,
                "matched_clients": ",".join(client_overlap),
                "ai_match_score": ai_score,
                "match_reason": "Exact source match + overlapping client",
            }
        )

    return sorted(matches, key=lambda row: row["ai_match_score"], reverse=True)


def slug(value):
    return str(value).lower().replace(" ", "_").replace(",", "_")


def render_hero():
    st.markdown(
        """
        <div class="hero">
            <div class="hero-grid">
                <div>
                    <div class="eyebrow">⚡ Hackathon Demo Prototype</div>
                    <h1 class="hero-title">Pull<span>Once</span></h1>
                    <div class="hero-tagline">Pull data once. Reuse it everywhere. A smarter way to request, track, and reuse client-source data pulls.</div>
                </div>
                <div class="hero-card">
                    <div class="flow-row"><span>1. Submit request</span><span class="flow-pill">UI</span></div>
                    <div class="flow-row"><span>2. Match same source + client</span><span class="flow-pill">Registry</span></div>
                    <div class="flow-row"><span>3. AI ranks reusable pulls</span><span class="flow-pill">Demo AI</span></div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_result(result):
    if not result:
        return

    if result["kind"] == "ai_matches":
        best = result["best"]
        st.markdown(
            f"""
            <div class="ai-card">
                <h3 style="margin-top:0;">AI-powered best reuse recommendation</h3>
                <p>The platform found previous pulls with the exact same source and at least one overlapping client. Date range and columns are ignored for this match logic.</p>
                <p><b>Recommended request:</b> {best['request_id']} &nbsp; | &nbsp; <b>AI match score:</b> {best['ai_match_score']}%</p>
                <p><b>Why selected:</b> {best['match_reason']}</p>
                <p><b>Matched clients:</b> {best['matched_clients']}</p>
                                <p><b>Reusable path:</b></p>
                <div class="path-box">{best['output_path']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("#### All previous useful pulls found")
        display_cols = [
            "request_id", "clients", "source", "start_date", "end_date", "columns",
            "matched_clients", "ai_match_score", "output_path",
        ]
        st.dataframe(pd.DataFrame(result["matches"])[display_cols], use_container_width=True, hide_index=True)

    elif result["kind"] == "created":
        st.markdown(
            f"""
            <div class="result-card-neutral">
                <h3 style="margin-top:0;">New data pull request created</h3>
                <p>No previous pull with the same source had an overlapping client. A mock Spark job was created and completed for this request.</p>
                <p><b>Request ID:</b> {result['request_id']}</p>
                <p><b>Output path:</b></p>
                <div class="path-box">{result['output_path']}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_column_checkboxes(source):
    columns = SOURCE_COLUMNS[source]
    mandatory = [col for col in MANDATORY_COLUMNS if col in columns]
    optional = [col for col in columns if col not in mandatory]

    st.markdown("**Required columns**")
    st.caption("Transaction ID, Time, and Hierarchy ID are mandatory and cannot be deselected. Optional columns are selected by default.")
    st.markdown('<div class="checkbox-box">', unsafe_allow_html=True)

    selected = list(mandatory)

    st.markdown("**Mandatory columns**")
    mandatory_grid = st.columns(3)
    for index, col_name in enumerate(mandatory):
        with mandatory_grid[index % 3]:
            st.checkbox(col_name, value=True, disabled=True, key=f"mandatory_{source}_{col_name}")

    st.markdown("**Optional columns**")
    select_all_optional = st.checkbox("Select all optional columns", value=True, key=f"select_all_optional_{source}")
    optional_grid = st.columns(3)
    for index, col_name in enumerate(optional):
        with optional_grid[index % 3]:
            checked = st.checkbox(col_name, value=select_all_optional, key=f"col_{source}_{col_name}")
            if checked:
                selected.append(col_name)

    st.markdown('</div>', unsafe_allow_html=True)
    return selected


def create_request_tab():
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<h2 class="section-title">Create Data Pull Request</h2>', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        clients = st.multiselect("Client", CLIENTS, default=["Walmart"], key="create_clients")
    with col2:
        source = st.selectbox("Source", SOURCES, index=0, key="create_source")

    selected_columns = render_column_checkboxes(source)

    col3, col4 = st.columns(2)
    with col3:
        start_date = st.date_input("Start date", value=date(2026, 4, 10))
    with col4:
        end_date = st.date_input("End date", value=date(2026, 4, 20))

    default_req_id = f"REQ-{1001 + len(st.session_state.requests)}"
    client_slug = slug("_".join(clients)) if clients else "select_client"
    default_path = f"/mapr/pullonce/{client_slug}/{slug(source)}/{default_req_id}/"
    output_path = st.text_input("Output path", value=default_path)

    submit = st.button("Check reuse and submit", type="primary")

    if submit:
        if not clients:
            st.error("Please select at least one client.")
        elif start_date > end_date:
            st.error("Start date cannot be after end date.")
        elif not selected_columns:
            st.error("Please select at least one column.")
        else:
            matches = find_previous_matches(
                st.session_state.requests,
                clients,
                source,
                start_date,
                end_date,
                selected_columns,
            )

            if matches:
                st.session_state.last_result = {
                    "kind": "ai_matches",
                    "best": matches[0],
                    "matches": matches,
                }
            else:
                request_id = default_req_id
                final_path = output_path or f"/mapr/pullonce/{client_slug}/{slug(source)}/{request_id}/"
                status_area = st.empty()
                progress = st.progress(0)
                for pct, label in [(20, "Queued"), (60, "Running mock Spark job"), (100, "Completed")]:
                    status_area.info(label)
                    progress.progress(pct)
                    time.sleep(0.5)

                new_request = {
                    "request_id": request_id,
                    "clients": ",".join(clients),
                    "source": source,
                    "start_date": start_date.strftime("%Y-%m-%d"),
                    "end_date": end_date.strftime("%Y-%m-%d"),
                    "columns": ",".join(selected_columns),
                    "status": "Completed",
                    "output_path": final_path,
                    "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
                }
                st.session_state.requests.insert(0, new_request)
                st.session_state.last_result = {
                    "kind": "created",
                    "request_id": request_id,
                    "output_path": final_path,
                }
                status_area.success("Mock Spark job completed")

    if st.session_state.last_result:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("### Result")
        render_result(st.session_state.last_result)

    st.markdown('</div>', unsafe_allow_html=True)


def registry_tab():
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.markdown('<h2 class="section-title">Data Pull Registry</h2>', unsafe_allow_html=True)

    df = pd.DataFrame(st.session_state.requests)
    c1, c2, c3 = st.columns([1, 1, 1.4])
    with c1:
        client_filter = st.selectbox("Filter client", ["All"] + CLIENTS, key="registry_client_filter")
    with c2:
        source_filter = st.selectbox("Filter source", ["All"] + SOURCES, key="registry_source_filter")
    with c3:
        search_text = st.text_input("Search output path / request ID", key="registry_search")

    filtered = df.copy()
    if client_filter != "All":
        filtered = filtered[filtered["clients"].str.contains(client_filter, case=False, na=False)]
    if source_filter != "All":
        filtered = filtered[filtered["source"] == source_filter]
    if search_text:
        mask = (
            filtered["request_id"].str.contains(search_text, case=False, na=False)
            | filtered["output_path"].str.contains(search_text, case=False, na=False)
        )
        filtered = filtered[mask]

    display_cols = [
        "request_id", "clients", "source", "start_date", "end_date",
        "columns", "status", "output_path", "created_at",
    ]
    st.dataframe(filtered[display_cols], use_container_width=True, hide_index=True)

    left, _ = st.columns([1, 5])
    with left:
        if st.button("Reset registry"):
            st.session_state.requests = [dict(row) for row in SEED_REQUESTS]
            st.session_state.last_result = None
            st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)


def main():
    init_state()
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
    render_hero()

    tab_create, tab_registry = st.tabs(["Create Request", "Data Pull Registry"])
    with tab_create:
        create_request_tab()
    with tab_registry:
        registry_tab()


if __name__ == "__main__":
    main()
