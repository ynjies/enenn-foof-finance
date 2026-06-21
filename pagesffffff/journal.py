import streamlit as st
import pandas as pd
from utils.db import get_conn, log_action
from datetime import date

BRAND = "#0F6E56"; BRAND2 = "#1B3A6B"

def next_reference(conn):
    last = conn.execute("SELECT reference FROM journal_entries ORDER BY id DESC LIMIT 1").fetchone()
    num = 1
    if last:
        try: num = int(last['reference'].split('-')[-1]) + 1
        except: num = 1
    return f"JV-2026-{num:05d}"

def show():
    ph = st.session_state.page_header
    ph("📒", "Journal Entries")
    conn = get_conn()
    tab1, tab2 = st.tabs(["📋  All Entries", "➕  New Entry"])

    with tab1:
        col_f, _ = st.columns([1,3])
        sf = col_f.selectbox("Status", ["All","draft","pending_approval","approved","posted"], label_visibility="collapsed")
        q = "SELECT je.*, u.name as creator FROM journal_entries je LEFT JOIN users u ON u.id=je.created_by"
        rows = conn.execute(q + (" WHERE je.status=? ORDER BY je.entry_date DESC" if sf != "All" else " ORDER BY je.entry_date DESC"),
                            (sf,) if sf != "All" else ()).fetchall()
        if not rows:
            st.info("No journal entries found.")

        STATUS_COLOR = {'draft':'#888','pending_approval':'#BA7517','approved':'#1D9E75','posted':'#0F6E56'}
        for je in rows:
            col = STATUS_COLOR.get(je['status'],'#888')
            with st.expander(f"**{je['reference']}**  ·  {je['entry_date']}  ·  {je['description']}"):
                lines = conn.execute("""
                    SELECT jl.*, a.code, a.name as acc_name,
                           fs.name as fund, pr.name as program
                    FROM journal_lines jl
                    JOIN accounts a ON a.id=jl.account_id
                    LEFT JOIN fund_sources fs ON fs.id=jl.fund_source_id
                    LEFT JOIN programs pr ON pr.id=jl.program_id
                    WHERE jl.journal_entry_id=?
                """, (je['id'],)).fetchall()

                df = pd.DataFrame([{
                    'Code': l['code'], 'Account': l['acc_name'],
                    'Fund': l['fund'] or '—', 'Program': l['program'] or '—',
                    'Debit': f"D {l['debit']:,.2f}" if l['debit'] else '',
                    'Credit': f"D {l['credit']:,.2f}" if l['credit'] else '',
                } for l in lines])
                st.dataframe(df, use_container_width=True, hide_index=True)

                td = sum(l['debit'] for l in lines)
                tc = sum(l['credit'] for l in lines)
                balanced = abs(td - tc) < 0.01
                st.markdown(
                    f"**Debit:** D {td:,.2f} &nbsp;|&nbsp; **Credit:** D {tc:,.2f} &nbsp;|&nbsp; "
                    f"{'✅ Balanced' if balanced else '❌ NOT balanced'}  "
                    f"&nbsp;&nbsp;<span style='background:{col};color:#fff;padding:2px 10px;"
                    f"border-radius:20px;font-size:12px'>{je['status']}</span>",
                    unsafe_allow_html=True
                )

                role = st.session_state.user['role']
                ca, cb, cc, _ = st.columns([1,1,1,3])
                if je['status'] == 'draft' and role in ('admin','finance_manager','finance_officer'):
                    if ca.button("Submit", key=f"sub_{je['id']}", type="primary"):
                        conn.execute("UPDATE journal_entries SET status='pending_approval' WHERE id=?", (je['id'],))
                        conn.commit(); st.rerun()
                if je['status'] == 'pending_approval' and role in ('admin','approver','finance_manager'):
                    if cb.button("✅ Post", key=f"app_{je['id']}", type="primary"):
                        conn.execute("UPDATE journal_entries SET status='posted', approved_by=? WHERE id=?",
                                     (st.session_state.user['id'], je['id']))
                        conn.commit()
                        log_action(st.session_state.user['id'], 'approve', 'journal_entries', je['id'])
                        st.rerun()
                    if cc.button("❌ Reject", key=f"rej_{je['id']}"):
                        conn.execute("UPDATE journal_entries SET status='draft' WHERE id=?", (je['id'],))
                        conn.commit(); st.rerun()

    with tab2:
        st.markdown(f"<div style='font-size:15px;font-weight:700;color:{BRAND2};margin-bottom:12px'>New Journal Entry</div>",
                    unsafe_allow_html=True)
        accounts     = conn.execute("SELECT id, code, name FROM accounts ORDER BY code").fetchall()
        fund_sources = conn.execute("SELECT id, name FROM fund_sources WHERE status='active'").fetchall()
        programs     = conn.execute("SELECT id, name FROM programs WHERE status='active'").fetchall()

        acc_opts = {f"{a['code']} — {a['name']}": a['id'] for a in accounts}
        fs_opts  = {"(none)": None, **{f['name']: f['id'] for f in fund_sources}}
        pr_opts  = {"(none)": None, **{p['name']: p['id'] for p in programs}}

        ref = next_reference(conn)
        c1, c2, c3 = st.columns([1,1,2])
        c1.text_input("Reference", value=ref, disabled=True)
        entry_date  = c2.date_input("Date", value=date.today())
        description = c3.text_input("Description *")

        if 'je_lines' not in st.session_state:
            st.session_state.je_lines = [{} for _ in range(2)]

        st.markdown("**Journal Lines**")
        header = st.columns([2.5,1.5,1.5,1,1])
        for h, t in zip(header, ['Account','Fund Source','Program','Debit (D)','Credit (D)']):
            h.markdown(f"<span style='font-size:12px;color:#666;font-weight:600'>{t}</span>", unsafe_allow_html=True)

        for i in range(len(st.session_state.je_lines)):
            ca, cb, cc, cd, ce = st.columns([2.5,1.5,1.5,1,1])
            ak = ca.selectbox("Acc", list(acc_opts.keys()), key=f"a{i}", label_visibility="collapsed")
            fk = cb.selectbox("FS",  list(fs_opts.keys()),  key=f"f{i}", label_visibility="collapsed")
            pk = cc.selectbox("Pr",  list(pr_opts.keys()),  key=f"p{i}", label_visibility="collapsed")
            dr = cd.number_input("Dr", min_value=0.0, step=100.0, key=f"d{i}", label_visibility="collapsed")
            cr = ce.number_input("Cr", min_value=0.0, step=100.0, key=f"c{i}", label_visibility="collapsed")
            st.session_state.je_lines[i] = {
                'account_id': acc_opts[ak], 'fund_source_id': fs_opts[fk],
                'program_id': pr_opts[pk], 'debit': dr, 'credit': cr
            }

        if st.button("➕ Add line"):
            st.session_state.je_lines.append({})
            st.rerun()

        td = sum(l.get('debit',0) for l in st.session_state.je_lines)
        tc = sum(l.get('credit',0) for l in st.session_state.je_lines)
        balanced = abs(td - tc) < 0.01
        st.markdown(
            f"**Total Debit:** D {td:,.2f} &nbsp;|&nbsp; **Total Credit:** D {tc:,.2f} &nbsp;|&nbsp; "
            f"{'✅ Balanced' if balanced else '❌ Debits must equal credits'}",
            unsafe_allow_html=True
        )
        st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

        if st.button("💾 Save as Draft", type="primary", disabled=not balanced or not description):
            je_id = conn.execute("""
                INSERT INTO journal_entries (reference,entry_date,description,status,created_by)
                VALUES (?,?,?,'draft',?)
            """, (ref, str(entry_date), description, st.session_state.user['id'])).lastrowid
            for line in st.session_state.je_lines:
                if line.get('account_id') and (line.get('debit',0) > 0 or line.get('credit',0) > 0):
                    conn.execute("""
                        INSERT INTO journal_lines
                        (journal_entry_id,account_id,fund_source_id,program_id,debit,credit,narration)
                        VALUES (?,?,?,?,?,?,?)
                    """, (je_id, line['account_id'], line['fund_source_id'], line['program_id'],
                          line['debit'], line['credit'], description))
            conn.commit()
            log_action(st.session_state.user['id'], 'create', 'journal_entries', je_id)
            del st.session_state.je_lines
            st.success(f"✅ {ref} saved as draft!")
            st.rerun()
    conn.close()
