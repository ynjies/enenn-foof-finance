import streamlit as st
import pandas as pd
import plotly.express as px
from utils.db import get_conn

BRAND = "#0F6E56"; BRAND2 = "#1B3A6B"

def show():
    ph = st.session_state.page_header
    ph("📈", "Reports")
    conn = get_conn()

    report = st.selectbox("Select report", [
        "Trial Balance","Income & Expenditure",
        "Program Summary","Payments Summary",
        "Fund Source Summary","Audit Log"
    ], label_visibility="collapsed")

    st.markdown(f"<div style='font-size:18px;font-weight:700;color:{BRAND2};margin:12px 0 16px'>{report}</div>",
                unsafe_allow_html=True)

    if report == "Trial Balance":
        rows = conn.execute("""
            SELECT a.code, a.name, a.type, a.category,
                   COALESCE(SUM(jl.debit),0) as dr,
                   COALESCE(SUM(jl.credit),0) as cr
            FROM accounts a
            LEFT JOIN journal_lines jl ON jl.account_id=a.id
            LEFT JOIN journal_entries je ON je.id=jl.journal_entry_id AND je.status='posted'
            GROUP BY a.id ORDER BY a.code
        """).fetchall()
        df = pd.DataFrame([dict(r) for r in rows])
        if df.empty:
            st.info("No posted entries yet.")
        else:
            df['Balance'] = df['dr'] - df['cr']
            df['dr'] = df['dr'].apply(lambda x: f"D {x:,.2f}")
            df['cr'] = df['cr'].apply(lambda x: f"D {x:,.2f}")
            df['Balance'] = df['Balance'].apply(lambda x: f"D {x:,.2f}")
            df.columns = ['Code','Account','Type','Category','Total Debit','Total Credit','Balance']
            st.dataframe(df, use_container_width=True, hide_index=True)

    elif report == "Income & Expenditure":
        rows = conn.execute("""
            SELECT a.type, a.category, a.name,
                   COALESCE(SUM(jl.credit)-SUM(jl.debit),0) as net
            FROM accounts a
            JOIN journal_lines jl ON jl.account_id=a.id
            JOIN journal_entries je ON je.id=jl.journal_entry_id AND je.status='posted'
            WHERE a.type IN ('revenue','expense')
            GROUP BY a.id ORDER BY a.type, a.category
        """).fetchall()
        if not rows:
            st.info("No posted income or expense entries yet.")
        else:
            df = pd.DataFrame([dict(r) for r in rows])
            inc = df[df['type']=='revenue']['net'].sum()
            exp = abs(df[df['type']=='expense']['net'].sum())
            sur = inc - exp
            c1, c2, c3 = st.columns(3)
            c1.metric("Total Income", f"D {inc:,.0f}")
            c2.metric("Total Expenditure", f"D {exp:,.0f}")
            c3.metric("Surplus / Deficit", f"D {sur:,.0f}", delta="Surplus" if sur >= 0 else "Deficit")
            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown("**Income**")
                d = df[df['type']=='revenue'][['category','name','net']].copy()
                d['net'] = d['net'].apply(lambda x: f"D {x:,.2f}")
                d.columns = ['Category','Account','Amount']
                st.dataframe(d, use_container_width=True, hide_index=True)
            with col_b:
                st.markdown("**Expenditure**")
                d = df[df['type']=='expense'][['category','name','net']].copy()
                d['net'] = d['net'].apply(lambda x: f"D {abs(x):,.2f}")
                d.columns = ['Category','Account','Amount']
                st.dataframe(d, use_container_width=True, hide_index=True)
            fig = px.bar(pd.DataFrame({'Item':['Income','Expenditure'],'Amount':[inc,exp]}),
                         x='Item', y='Amount',
                         color='Item', color_discrete_map={'Income':BRAND,'Expenditure':'#D85A30'})
            fig.update_layout(showlegend=False, height=280, margin=dict(t=10,b=0))
            st.plotly_chart(fig, use_container_width=True)

    elif report == "Program Summary":
        rows = conn.execute("SELECT name,type,status,budget,spent,start_date,end_date,location,beneficiaries FROM programs ORDER BY status").fetchall()
        df = pd.DataFrame([dict(r) for r in rows])
        if df.empty: st.info("No programs.")
        else:
            df['Progress'] = (df['spent']/df['budget']*100).round(1).astype(str) + '%'
            df['budget'] = df['budget'].apply(lambda x: f"D {x:,.0f}")
            df['spent']  = df['spent'].apply(lambda x: f"D {x:,.0f}")
            df.columns = ['Name','Type','Status','Budget','Spent','Start','End','Location','Beneficiaries','Progress']
            st.dataframe(df, use_container_width=True, hide_index=True)

    elif report == "Payments Summary":
        rows = conn.execute("""
            SELECT p.payment_type, p.payee_name, p.amount, p.method, p.status,
                   p.payment_date, fs.name as fund, pr.name as program
            FROM payments p
            LEFT JOIN fund_sources fs ON fs.id=p.fund_source_id
            LEFT JOIN programs pr ON pr.id=p.program_id
            ORDER BY p.created_at DESC
        """).fetchall()
        df = pd.DataFrame([dict(r) for r in rows])
        if df.empty: st.info("No payments.")
        else:
            paid = df[df['status']=='paid']['amount'].sum()
            pend = df[df['status']=='pending']['amount'].sum()
            c1, c2 = st.columns(2)
            c1.metric("Total Paid", f"D {paid:,.0f}")
            c2.metric("Pending Approval", f"D {pend:,.0f}")
            df['amount'] = df['amount'].apply(lambda x: f"D {x:,.2f}")
            df.columns = ['Type','Payee','Amount','Method','Status','Date','Fund','Program']
            st.dataframe(df, use_container_width=True, hide_index=True)

    elif report == "Fund Source Summary":
        rows = conn.execute("""
            SELECT fs.name, fs.type, fs.donor_name, fs.total_amount,
                   COALESCE(SUM(CASE WHEN jl.debit>0 THEN jl.debit ELSE 0 END),0) as disbursed
            FROM fund_sources fs
            LEFT JOIN journal_lines jl ON jl.fund_source_id=fs.id
            LEFT JOIN journal_entries je ON je.id=jl.journal_entry_id AND je.status='posted'
            GROUP BY fs.id
        """).fetchall()
        df = pd.DataFrame([dict(r) for r in rows])
        df['Remaining'] = df['total_amount'] - df['disbursed']
        for col in ['total_amount','disbursed','Remaining']:
            df[col] = df[col].apply(lambda x: f"D {x:,.0f}")
        df.columns = ['Fund Source','Type','Donor','Total','Disbursed','Remaining']
        st.dataframe(df, use_container_width=True, hide_index=True)

    elif report == "Audit Log":
        rows = conn.execute("""
            SELECT al.created_at, u.name as user, al.action, al.table_name, al.notes
            FROM audit_logs al LEFT JOIN users u ON u.id=al.user_id
            ORDER BY al.created_at DESC LIMIT 100
        """).fetchall()
        df = pd.DataFrame([dict(r) for r in rows])
        if df.empty: st.info("No audit entries yet.")
        else:
            df.columns = ['Timestamp','User','Action','Table','Notes']
            st.dataframe(df, use_container_width=True, hide_index=True)

    conn.close()
