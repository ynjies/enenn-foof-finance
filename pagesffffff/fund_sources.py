import streamlit as st
from utils.db import get_conn, log_action
from datetime import date

BRAND2 = "#1B3A6B"

def show():
    ph = st.session_state.page_header
    ph("💰", "Fund Sources")
    conn = get_conn()
    tab1, tab2 = st.tabs(["📋  Fund Sources", "➕  Add Source"])

    with tab1:
        rows = conn.execute("SELECT * FROM fund_sources ORDER BY type, name").fetchall()
        type_cfg = {'grant':('🏛️','#DBEAFE','#1E40AF'),
                    'donation':('🤝','#D1FAE5','#065F46'),
                    'self_funding':('🏢','#EDE9FE','#5B21B6'),
                    'other':('💼','#F3F4F6','#374151')}
        for fs in rows:
            icon, bg, fg = type_cfg.get(fs['type'], ('💰','#eee','#333'))
            with st.expander(f"{icon}  **{fs['name']}**  ·  D {fs['total_amount']:,.0f}"):
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Total Allocated", f"D {fs['total_amount']:,.0f}")
                c2.markdown(f"**Donor**\n\n{fs['donor_name'] or '—'}")
                c3.markdown(f"**Start**\n\n{fs['start_date'] or '—'}")
                c4.markdown(f"**End**\n\n{fs['end_date'] or '—'}")
                st.markdown(f'<span style="background:{bg};color:{fg};padding:3px 10px;border-radius:20px;font-size:12px;font-weight:600">{fs["type"].replace("_"," ").title()}</span>', unsafe_allow_html=True)

    with tab2:
        st.markdown(f"<div style='font-size:15px;font-weight:700;color:{BRAND2};margin-bottom:12px'>Add Fund Source</div>",
                    unsafe_allow_html=True)
        with st.form("new_fs", clear_on_submit=True):
            c1, c2 = st.columns(2)
            name      = c1.text_input("Fund source name *")
            fs_type   = c2.selectbox("Type", ['grant','donation','self_funding','other'])
            donor     = c1.text_input("Donor / organisation name")
            total_amt = c2.number_input("Total amount (GMD)", min_value=0.0, step=1000.0)
            start_d   = c1.date_input("Start date", value=date.today())
            end_d     = c2.date_input("End date", value=date.today())
            if st.form_submit_button("💾 Save Fund Source", type="primary", use_container_width=True):
                if not name:
                    st.error("Name required")
                else:
                    fid = conn.execute("""
                        INSERT INTO fund_sources (name,type,donor_name,total_amount,start_date,end_date)
                        VALUES (?,?,?,?,?,?)
                    """, (name, fs_type, donor, total_amt, str(start_d), str(end_d))).lastrowid
                    conn.commit()
                    log_action(st.session_state.user['id'], 'create', 'fund_sources', fid)
                    st.success(f"✅ '{name}' added!")
                    st.rerun()
    conn.close()
