import streamlit as st
from utils.db import get_conn, log_action
from datetime import date

BRAND = "#0F6E56"; BRAND2 = "#1B3A6B"

def show():
    ph = st.session_state.page_header
    ph("🎯", "Programs")
    conn = get_conn()
    tab1, tab2 = st.tabs(["📋  All Programs", "➕  New Program"])

    with tab1:
        programs = conn.execute("SELECT * FROM programs ORDER BY status, name").fetchall()
        if not programs:
            st.info("No programs yet.")
        status_cfg = {'active':('#D1FAE5','#065F46','🟢'),
                      'planned':('#DBEAFE','#1E40AF','🔵'),
                      'completed':('#F3F4F6','#374151','✅'),
                      'suspended':('#FEE2E2','#991B1B','🔴')}
        for p in programs:
            pct = (p['spent'] / p['budget'] * 100) if p['budget'] > 0 else 0
            bg, fg, icon = status_cfg.get(p['status'], ('#eee','#333','•'))
            bar_color = BRAND if pct < 80 else "#BA7517" if pct < 100 else "#D85A30"
            with st.expander(f"{icon}  **{p['name']}**  ·  {p['location'] or ''}  ·  D {p['budget']:,.0f} budget"):
                c1, c2, c3, c4 = st.columns(4)
                c1.metric("Budget", f"D {p['budget']:,.0f}")
                c2.metric("Spent", f"D {p['spent']:,.0f}")
                c3.metric("Progress", f"{pct:.0f}%")
                c4.metric("Beneficiaries", f"{p['beneficiaries']:,}" if p['beneficiaries'] else "—")
                st.markdown(f"""
                <div style="background:#e0f0ea;border-radius:6px;height:10px;overflow:hidden;margin:8px 0">
                  <div style="background:{bar_color};width:{min(pct,100):.0f}%;height:10px;border-radius:6px"></div>
                </div>
                """, unsafe_allow_html=True)
                c1.markdown(f"**Type:** {p['type'] or '—'}")
                c2.markdown(f"**Start:** {p['start_date'] or '—'}")
                c3.markdown(f"**End:** {p['end_date'] or '—'}")
                st.markdown(f'<span style="background:{bg};color:{fg};padding:3px 10px;border-radius:20px;font-size:12px;font-weight:600">{p["status"].title()}</span>', unsafe_allow_html=True)
                if p['description']:
                    st.caption(p['description'])

    with tab2:
        st.markdown(f"<div style='font-size:15px;font-weight:700;color:{BRAND2};margin-bottom:12px'>Add New Program</div>",
                    unsafe_allow_html=True)
        with st.form("new_program", clear_on_submit=True):
            c1, c2 = st.columns(2)
            name    = c1.text_input("Program name *")
            ptype   = c2.text_input("Type (e.g. Borehole drilling)")
            budget  = c1.number_input("Budget (GMD)", min_value=0.0, step=1000.0)
            loc     = c2.text_input("Location")
            start_d = c1.date_input("Start date", value=date.today())
            end_d   = c2.date_input("End date", value=date.today())
            benfic  = c1.number_input("Beneficiaries", min_value=0, step=10)
            desc    = st.text_area("Description", height=80)
            if st.form_submit_button("💾 Save Program", type="primary", use_container_width=True):
                if not name:
                    st.error("Program name is required")
                else:
                    pid = conn.execute("""
                        INSERT INTO programs (name,type,description,budget,start_date,end_date,location,beneficiaries)
                        VALUES (?,?,?,?,?,?,?,?)
                    """, (name, ptype, desc, budget, str(start_d), str(end_d), loc, benfic)).lastrowid
                    conn.commit()
                    log_action(st.session_state.user['id'], 'create', 'programs', pid)
                    st.success(f"✅ Program '{name}' created!")
                    st.rerun()
    conn.close()
