import streamlit as st
import pandas as pd
from data.partners import partners
from lib.validate_cdr import validate_cdr, SAMPLE_VALID, SAMPLE_INVALID

st.set_page_config(page_title="Monta Roaming Ops", page_icon="⚡", layout="wide")

# ── Header ────────────────────────────────────────────────────────
st.markdown("## ⚡ Monta — Roaming Operations Toolkit")

active  = sum(1 for p in partners if p["status"] == "active")
errors  = sum(1 for p in partners if p["status"] == "error")
cdrs    = sum(p["cdrs"] for p in partners)
issues  = sum(1 for p in partners if p["issues"])

c1,c2,c3,c4 = st.columns(4)
c1.metric("Active Partners", active)
c2.metric("Partners with Issues", issues, delta=f"{errors} in error", delta_color="inverse")
c3.metric("CDRs This Month", f"{cdrs:,}")
c4.metric("Live Sessions", sum(142 if p["name"]=="Ionity" else 89 if p["name"]=="Allego" else 0 for p in partners))

st.divider()

# ── Tabs ──────────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["🌐 Partner Registry", "🔍 CDR Validator", "⚠️ Issues Tracker"])

# TAB 1 — PARTNER REGISTRY
with tab1:
    col1, col2 = st.columns([2,1])
    with col1:
        search = st.text_input("Search partner", placeholder="Type partner name...")
    with col2:
        ptype = st.selectbox("Filter by type", ["All", "CPO", "EMP"])

    filtered = [
        p for p in partners
        if (ptype == "All" or p["type"] == ptype)
        and search.lower() in p["name"].lower()
    ]

    def status_icon(s):
        return "🟢" if s == "active" else "🟡" if s == "pending" else "🔴"

    rows = []
    for p in filtered:
        rows.append({
            "Partner":      p["name"],
            "Type":         p["type"],
            "Status":       f"{status_icon(p['status'])} {p['status'].upper()}",
            "OCPI":         p["ocpi"],
            "Health":       f"{p['health']}%",
            "Last Sync":    p["last_sync"],
            "CDRs/month":   f"{p['cdrs']:,}",
            "Issues":       len(p["issues"]),
        })

    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)

    # Issue detail expander
    for p in filtered:
        if p["issues"]:
            with st.expander(f"⚠️ {p['name']} — {len(p['issues'])} issue(s)"):
                for iss in p["issues"]:
                    st.error(iss)


# TAB 2 — CDR VALIDATOR
with tab2:
    col_left, col_right = st.columns(2)

    with col_left:
        st.markdown("**Paste CDR JSON**")
        b1, b2 = st.columns(2)
        if b1.button("Load valid CDR"):
            st.session_state["cdr_input"] = SAMPLE_VALID
        if b2.button("Load invalid CDR"):
            st.session_state["cdr_input"] = SAMPLE_INVALID

        cdr_text = st.text_area(
            "CDR JSON",
            value=st.session_state.get("cdr_input", ""),
            height=380,
            label_visibility="collapsed",
            placeholder="Paste OCPI CDR JSON here..."
        )
        run = st.button("✅ Validate CDR", use_container_width=True, type="primary")

    with col_right:
        st.markdown("**Validation Report**")
        if run and cdr_text.strip():
            report = validate_cdr(cdr_text)
            overall = report["overall"]

            if overall == "VALID":
                st.success(f"✅ {overall} — {report['summary']}")
            elif overall == "WARNING":
                st.warning(f"⚠️ {overall} — {report['summary']}")
            else:
                st.error(f"❌ {overall} — {report['summary']}")

            st.markdown("---")
            for r in report["results"]:
                icon = "✅" if r["status"] == "pass" else "⚠️" if r["status"] == "warning" else "❌"
                if r["status"] == "pass":
                    st.markdown(f"{icon} `{r['field']}` — {r['message']}")
                elif r["status"] == "warning":
                    st.warning(f"`{r['field']}` — {r['message']}")
                else:
                    st.error(f"`{r['field']}` — {r['message']}")
        elif run:
            st.info("Paste a CDR first then click Validate.")
        else:
            st.info("👈 Paste a CDR and click Validate to see results.")


# TAB 3 — ISSUES TRACKER
with tab3:
    all_issues = [
        {"partner": p["name"], "type": p["type"], "status": p["status"], "issue": iss}
        for p in partners for iss in p["issues"]
    ]

    critical = [i for i in all_issues if i["status"] == "error"]
    warnings_list = [i for i in all_issues if i["status"] != "error"]

    if critical:
        st.markdown("### 🔴 Critical — Integration Down")
        for i in critical:
            st.error(f"**{i['partner']}** ({i['type']}) — {i['issue']}")

    if warnings_list:
        st.markdown("### 🟡 Warnings — Needs Attention")
        for i in warnings_list:
            st.warning(f"**{i['partner']}** ({i['type']}) — {i['issue']}")

    if not all_issues:
        st.success("✅ No issues across all roaming partners.")

    st.divider()
    st.markdown("**Summary**")
    st.markdown(f"- {len(critical)} critical issue(s) requiring immediate action")
    st.markdown(f"- {len(warnings_list)} warning(s) to monitor")
    st.markdown(f"- {len(partners) - len(set(i['partner'] for i in all_issues))} partners fully healthy")