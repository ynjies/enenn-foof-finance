import streamlit as st
import pandas as pd
import plotly.express as px
from utils.db import get_conn

BRAND = "#0F6E56"; BRAND2 = "#1B3A6B"; LIGHT = "#E8F5F0"

def show():
    ph = st.session_state.page_header
    ph("📊", "Dashboard — FY 2026")
    conn = get_conn()

    total_income = conn.execute("""
        SELECT COALESCE(SUM(jl.credit),0) FROM journal_lines jl
        JOIN accounts a ON a.id=jl.account_id
        JOIN journal_entries je ON je.id=jl.journal_entry_id
        WHERE a.type='revenue' AND je.status='posted'
    """).fetchone()[0]

    total_expense = conn.execute("""
        SELECT COALESCE(SUM(jl.debit),0) FROM journal_lines jl
        JOIN accounts a ON a.id=jl.account_id
        JOIN journal_entries je ON je.id=jl.journal_entry_id
        WHERE a.type='expense' AND je.status='posted'
    """).fetchone()[0]

    pending_payments = conn.execute("SELECT COUNT(*) FROM payments WHERE status='pending'").fetchone()[0]
    active_programs  = conn.execute("SELECT COUNT(*) FROM programs WHERE status='active'").fetchone()[0]
    surplus = total_income - total_expense

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("💵 Total Income (GMD)",       f"D {total_income:,.0f}")
    c2.metric("💸 Total Expenditure (GMD)",  f"D {total_expense:,.0f}")
    c3.metric("📈 Surplus / Deficit",        f"D {surplus:,.0f}",
              delta="Surplus" if surplus >= 0 else "Deficit")
    c4.metric("⏳ Pending Payments",          str(pending_payments))

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
    st.markdown(f"<div style='font-size:15px;font-weight:700;color:{BRAND2};margin-bottom:10px'>Program Progress</div>",
                unsafe_allow_html=True)

    programs = conn.execute("SELECT name, budget, spent, status, location FROM programs ORDER BY budget DESC").fetchall()
    col_a, col_b = st.columns([1.5, 1])

    with col_a:
        for p in programs:
            pct = (p['spent'] / p['budget'] * 100) if p['budget'] > 0 else 0
            bar_col = BRAND if pct < 80 else "#BA7517" if pct < 100 else "#D85A30"
            st.markdown(f"""
            <div style="background:#f8fffe;border:1px solid #cce8e0;border-radius:10px;
                        padding:12px 16px;margin-bottom:8px">
              <div style="display:flex;justify-content:space-between;margin-bottom:6px">
                <span style="font-weight:700;color:{BRAND2};font-size:13px">{p['name']}</span>
                <span style="font-size:11px;color:#999">{p['location'] or ''}</span>
              </div>
              <div style="background:#ddeee8;border-radius:6px;height:8px;overflow:hidden">
                <div style="background:{bar_col};width:{min(pct,100):.0f}%;height:8px;border-radius:6px"></div>
              </div>
              <div style="display:flex;justify-content:space-between;margin-top:5px;font-size:11px;color:#777">
                <span>D {p['spent']:,.0f} spent</span>
                <span><b>{pct:.0f}%</b> of D {p['budget']:,.0f}</span>
              </div>
            </div>
            """, unsafe_allow_html=True)

    with col_b:
        st.markdown(f"<div style='font-size:14px;font-weight:700;color:{BRAND2};margin-bottom:8px'>Income by Fund Source</div>",
                    unsafe_allow_html=True)
        fs_data = conn.execute("SELECT name, total_amount FROM fund_sources ORDER BY total_amount DESC").fetchall()
        if fs_data:
            df = pd.DataFrame(fs_data, columns=['name','amount'])
            fig = px.pie(df, values='amount', names='name',
                         color_discrete_sequence=[BRAND,'#1D9E75','#5DCAA5','#B5D4F4'],
                         hole=0.45)
            fig.update_layout(margin=dict(t=10,b=30,l=0,r=0), height=230,
                              legend=dict(font=dict(size=11), orientation='h', y=-0.2))
            fig.update_traces(textposition='inside', textinfo='percent')
            st.plotly_chart(fig, use_container_width=True)

    st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
    st.markdown(f"<div style='font-size:15px;font-weight:700;color:{BRAND2};margin-bottom:10px'>Recent Payments</div>",
                unsafe_allow_html=True)

    payments = conn.execute("""
        SELECT p.payee_name, p.amount, p.payment_type, p.status, p.payment_date
        FROM payments p ORDER BY p.created_at DESC LIMIT 6
    """).fetchall()

    STATUS_CFG = {
        'pending':  ('#FEF3C7','#92400E','⏳'),
        'approved': ('#DBEAFE','#1E40AF','✅'),
        'paid':     ('#D1FAE5','#065F46','💸'),
        'rejected': ('#FEE2E2','#991B1B','❌'),
    }

    if payments:
        cols = st.columns(3)
        for i, pay in enumerate(payments):
            bg, fg, icon = STATUS_CFG.get(pay['status'], ('#f5f5f5','#333','•'))
            with cols[i % 3]:
                st.markdown(f"""
                <div style="border:1px solid #dde8e4;border-radius:10px;padding:12px 14px;margin-bottom:8px">
                  <div style="font-weight:700;font-size:13px;color:{BRAND2}">{pay['payee_name']}</div>
                  <div style="font-size:20px;font-weight:800;color:{BRAND};margin:4px 0">D {pay['amount']:,.0f}</div>
                  <div style="font-size:11px;color:#999;margin-bottom:6px">{pay['payment_type']} · {pay['payment_date'] or '—'}</div>
                  <span style="background:{bg};color:{fg};padding:3px 10px;border-radius:20px;
                               font-size:11px;font-weight:700">{icon} {pay['status'].title()}</span>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.info("No payments recorded yet.")
    conn.close()
