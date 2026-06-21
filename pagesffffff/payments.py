import streamlit as st
import pandas as pd
from utils.db import get_conn, log_action
from datetime import date

BRAND = "#0F6E56"; BRAND2 = "#1B3A6B"

STATUS_CFG = {
    'pending':  ('#FEF3C7','#92400E','⏳ Pending'),
    'approved': ('#DBEAFE','#1E40AF','✅ Approved'),
    'paid':     ('#D1FAE5','#065F46','💸 Paid'),
    'rejected': ('#FEE2E2','#991B1B','❌ Rejected'),
}

def status_badge(s):
    bg, fg, label = STATUS_CFG.get(s, ('#eee','#333', s))
    return f'<span style="background:{bg};color:{fg};padding:3px 10px;border-radius:20px;font-size:12px;font-weight:600">{label}</span>'

def show():
    ph = st.session_state.page_header
    ph("💳", "Payments")
    conn = get_conn()
    fund_sources = conn.execute("SELECT id, name FROM fund_sources WHERE status='active'").fetchall()
    programs     = conn.execute("SELECT id, name FROM programs WHERE status='active'").fetchall()
    fs_opts = {"(none)": None, **{f['name']: f['id'] for f in fund_sources}}
    pr_opts = {"(none)": None, **{p['name']: p['id'] for p in programs}}

    tab1, tab2 = st.tabs(["📋  All Payments", "➕  Record Payment"])

    with tab1:
        col_f, col_s = st.columns([1,3])
        status_filter = col_f.selectbox("Filter", ["All","pending","approved","paid","rejected"], label_visibility="collapsed")
        q = """SELECT p.*, fs.name as fund, pr.name as program, u.name as creator
               FROM payments p
               LEFT JOIN fund_sources fs ON fs.id=p.fund_source_id
               LEFT JOIN programs pr ON pr.id=p.program_id
               LEFT JOIN users u ON u.id=p.created_by"""
        rows = conn.execute(q + (" WHERE p.status=? ORDER BY p.created_at DESC" if status_filter != "All" else " ORDER BY p.created_at DESC"),
                            (status_filter,) if status_filter != "All" else ()).fetchall()

        if not rows:
            st.info("No payments found.")
        else:
            for pay in rows:
                bg, fg, label = STATUS_CFG.get(pay['status'], ('#eee','#333', pay['status']))
                with st.expander(f"**{pay['payee_name']}** — D {pay['amount']:,.0f}   ·   {pay['payment_type']}   ·   {pay['payment_date'] or '—'}"):
                    c1, c2, c3, c4 = st.columns(4)
                    c1.markdown(f"**Method**\n\n{pay['method']}")
                    c2.markdown(f"**Fund**\n\n{pay['fund'] or '—'}")
                    c3.markdown(f"**Program**\n\n{pay['program'] or '—'}")
                    c4.markdown(f"**By**\n\n{pay['creator']}")
                    if pay['notes']:
                        st.caption(f"📝 {pay['notes']}")
                    st.markdown(status_badge(pay['status']), unsafe_allow_html=True)

                    role = st.session_state.user['role']
                    st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
                    ba, bb, bc = st.columns([1,1,4])
                    if pay['status'] == 'pending' and role in ('admin','approver','finance_manager'):
                        if ba.button("✅ Approve", key=f"ap_{pay['id']}", type="primary"):
                            conn.execute("UPDATE payments SET status='approved', approved_by=? WHERE id=?",
                                         (st.session_state.user['id'], pay['id']))
                            conn.commit(); st.rerun()
                        if bb.button("❌ Reject", key=f"rj_{pay['id']}"):
                            conn.execute("UPDATE payments SET status='rejected' WHERE id=?", (pay['id'],))
                            conn.commit(); st.rerun()
                    if pay['status'] == 'approved' and role in ('admin','finance_manager','finance_officer'):
                        if ba.button("💸 Mark Paid", key=f"pd_{pay['id']}", type="primary"):
                            conn.execute("UPDATE payments SET status='paid', payment_date=? WHERE id=?",
                                         (str(date.today()), pay['id']))
                            conn.commit()
                            log_action(st.session_state.user['id'], 'update', 'payments', pay['id'], 'Marked paid')
                            st.rerun()

    with tab2:
        st.markdown(f"<div style='font-size:15px;font-weight:700;color:{BRAND2};margin-bottom:12px'>New Payment Request</div>",
                    unsafe_allow_html=True)
        payment_types = ['salary','supplier','contractor','grant_disbursement','utility','materials','other']
        with st.form("new_payment", clear_on_submit=True):
            c1, c2 = st.columns(2)
            payee_name   = c1.text_input("Payee name *")
            payment_type = c2.selectbox("Payment type *", payment_types)
            amount       = c1.number_input("Amount (GMD) *", min_value=0.0, step=100.0)
            method       = c2.selectbox("Method", ['bank_transfer','cash','mobile_money','cheque'])
            fund_key     = c1.selectbox("Fund source", list(fs_opts.keys()))
            program_key  = c2.selectbox("Program", list(pr_opts.keys()))
            payment_date = c1.date_input("Date", value=date.today())
            notes        = st.text_area("Notes / reference number", height=70)
            if st.form_submit_button("Submit Payment Request", type="primary", use_container_width=True):
                if not payee_name or amount <= 0:
                    st.error("Payee name and amount are required")
                else:
                    pid = conn.execute("""
                        INSERT INTO payments (payment_type,payee_name,amount,method,status,
                            payment_date,fund_source_id,program_id,created_by,notes)
                        VALUES (?,?,?,?,'pending',?,?,?,?,?)
                    """, (payment_type, payee_name, amount, method, str(payment_date),
                          fs_opts[fund_key], pr_opts[program_key],
                          st.session_state.user['id'], notes)).lastrowid
                    conn.commit()
                    log_action(st.session_state.user['id'], 'create', 'payments', pid)
                    st.success(f"✅ Payment of D {amount:,.0f} to **{payee_name}** submitted for approval.")
    conn.close()
