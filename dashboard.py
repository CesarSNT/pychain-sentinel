"""
PyChain Sentinel V2.0 — Dashboard Rediseñado
Correr: python -m streamlit run dashboard.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
 
import streamlit as st
import plotly.graph_objects as go
 
st.set_page_config(page_title="PyChain Sentinel", page_icon="🔗",
                   layout="wide", initial_sidebar_state="expanded")
 
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500;600&family=DM+Mono:wght@400;500&display=swap');
 
html,body,[class*="css"],.stApp{font-family:'DM Sans',sans-serif;background:#0E0F14;color:#E8E6E1}
 
/* Ocultar solo lo necesario */
#MainMenu{visibility:hidden}
footer{visibility:hidden}
.stDeployButton{display:none!important}
button[kind="header"]{display:none!important}
 
/* Header transparente pero visible para el boton sidebar */
header[data-testid="stHeader"]{
    background:transparent!important;
    border-bottom:none!important;
}
 
section[data-testid="stSidebar"]{background:#13141A!important;border-right:1px solid #1E2030!important}
section[data-testid="stSidebar"]>div{padding:0!important}
 
.sidebar-logo{background:linear-gradient(135deg,#5B6EF5,#9B5CF6);padding:28px 24px 22px;margin-bottom:8px}
.sidebar-logo h1{font-family:'Syne',sans-serif;font-size:20px;font-weight:800;color:white;letter-spacing:-0.5px;line-height:1.2}
.sidebar-logo p{font-size:11px;color:rgba(255,255,255,0.65);margin-top:4px}
 
.stRadio>div{gap:2px!important;padding:8px 12px}
.stRadio label{font-family:'DM Sans',sans-serif!important;font-size:13.5px!important;font-weight:500!important;color:#8B8FA8!important;padding:10px 14px!important;border-radius:10px!important;transition:all 0.15s!important;cursor:pointer!important}
.stRadio label:hover{background:#1A1C26!important;color:#E8E6E1!important}
 
.sidebar-stat{background:#1A1C26;border:1px solid #1E2030;border-radius:12px;padding:14px 16px;margin:4px 12px}
.sidebar-stat .val{font-family:'Syne',sans-serif;font-size:26px;font-weight:700;color:#5B6EF5;line-height:1}
.sidebar-stat .lbl{font-size:11px;color:#6B6F85;margin-top:4px;text-transform:uppercase;letter-spacing:0.8px;font-weight:500}
 
.main .block-container{padding:32px 40px 40px!important;max-width:1200px!important}
 
.page-header{margin-bottom:28px}
.page-header h2{font-family:'Syne',sans-serif;font-size:28px;font-weight:800;color:#F0EEE9;letter-spacing:-0.8px}
.page-header p{font-size:14px;color:#6B6F85;margin-top:6px}
 
.metric-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-bottom:28px}
.metric-card{background:#13141A;border:1px solid #1E2030;border-radius:16px;padding:20px 22px;position:relative;overflow:hidden;transition:border-color 0.2s}
.metric-card:hover{border-color:#5B6EF5}
.metric-card::before{content:'';position:absolute;top:0;left:0;right:0;height:3px;background:linear-gradient(90deg,#5B6EF5,#9B5CF6);border-radius:16px 16px 0 0}
.metric-card .icon{font-size:22px;margin-bottom:12px;display:block}
.metric-card .num{font-family:'Syne',sans-serif;font-size:32px;font-weight:700;color:#F0EEE9;line-height:1}
.metric-card .label{font-size:12px;color:#6B6F85;margin-top:6px;text-transform:uppercase;letter-spacing:0.8px;font-weight:500}
 
.block-card{background:#13141A;border:1px solid #1E2030;border-radius:14px;padding:18px 20px;margin-bottom:10px;transition:all 0.2s;position:relative}
.block-card:hover{border-color:#2D3050;transform:translateY(-1px)}
.block-card.genesis{border-left:3px solid #5B6EF5}
.block-card.valid{border-left:3px solid #22C55E}
.block-card.corrupt{border-left:3px solid #EF4444}
.block-index{font-family:'DM Mono',monospace;font-size:11px;color:#5B6EF5;font-weight:500;text-transform:uppercase;letter-spacing:1px;margin-bottom:6px}
.block-user{font-family:'Syne',sans-serif;font-size:16px;font-weight:700;color:#F0EEE9;margin-bottom:4px}
.block-action{font-size:13px;color:#8B8FA8;margin-bottom:10px}
.block-hash{font-family:'DM Mono',monospace;font-size:11px;color:#4B4F68;background:#0E0F14;padding:6px 10px;border-radius:8px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.block-meta{display:flex;gap:16px;margin-top:10px}
.block-meta span{font-size:11px;color:#6B6F85}
.block-meta strong{color:#8B8FA8}
 
.badge{display:inline-flex;align-items:center;gap:5px;padding:4px 10px;border-radius:20px;font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:0.5px}
.badge-ok{background:#0D2B1F;color:#22C55E;border:1px solid #166534}
.badge-error{background:#2B0D0D;color:#EF4444;border:1px solid #991B1B}
.badge-blue{background:#0D1A2B;color:#5B6EF5;border:1px solid #1E3A5F}
 
.stTextInput input,.stTextArea textarea{background:#13141A!important;border:1px solid #1E2030!important;border-radius:10px!important;color:#E8E6E1!important;font-family:'DM Sans',sans-serif!important;font-size:14px!important}
.stTextInput input:focus,.stTextArea textarea:focus{border-color:#5B6EF5!important;box-shadow:0 0 0 3px rgba(91,110,245,0.15)!important}
 
.stButton>button{background:linear-gradient(135deg,#5B6EF5,#9B5CF6)!important;color:white!important;border:none!important;border-radius:10px!important;font-family:'DM Sans',sans-serif!important;font-weight:600!important;font-size:14px!important;padding:10px 24px!important;transition:all 0.2s!important}
.stButton>button:hover{opacity:0.9!important;transform:translateY(-1px)!important;box-shadow:0 8px 25px rgba(91,110,245,0.35)!important}
 
.audit-row{display:flex;align-items:center;gap:14px;padding:12px 16px;background:#13141A;border:1px solid #1E2030;border-radius:10px;margin-bottom:6px}
.audit-idx{font-family:'DM Mono',monospace;font-size:12px;color:#5B6EF5;width:40px;flex-shrink:0}
.audit-hash{font-family:'DM Mono',monospace;font-size:11px;color:#4B4F68;flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
 
.alert{padding:16px 20px;border-radius:12px;margin:16px 0;font-size:14px;font-weight:500;display:flex;align-items:center;gap:10px}
.alert-success{background:#0D2B1F;border:1px solid #166534;color:#4ADE80}
.alert-danger{background:#2B0D0D;border:1px solid #991B1B;color:#F87171}
.section-divider{height:1px;background:linear-gradient(90deg,#1E2030,transparent);margin:24px 0}
.team-tag{display:inline-flex;align-items:center;gap:6px;background:#1A1C26;border:1px solid #1E2030;border-radius:20px;padding:5px 12px;font-size:12px;color:#8B8FA8;margin:2px}
</style>
""", unsafe_allow_html=True)
 
# ── Imports ───────────────────────────────────────────────────────────────────
from core.blockchain import PyChainSentinel
from storage.json_store import JsonStore
try:
    from storage.sqlite_store import SqliteStore
    store = SqliteStore("pychain.db")
except ImportError:
    store = JsonStore("blockchain_data.json")
 
if "blockchain" not in st.session_state:
    st.session_state.blockchain = PyChainSentinel(difficulty=3, store=store)
bc = st.session_state.blockchain
 
users = len(set(b.data.get("op","") for b in bc.chain[1:] if isinstance(b.data,dict)))
 
# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div class="sidebar-logo">
        <h1>🔗 PyChain<br>Sentinel</h1>
        <p>Motor de auditoría blockchain · V2.0</p>
    </div>
    """, unsafe_allow_html=True)
 
    page = st.radio("", ["📊  Dashboard","🔍  Explorador","➕  Nuevo Registro","🛡️  Auditoría","📄  Reporte PDF"], label_visibility="collapsed")
 
    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
    s = bc.summary()
    st.markdown(f"""
    <div class="sidebar-stat"><div class="val">{s['total_blocks']}</div><div class="lbl">Bloques totales</div></div>
    <div class="sidebar-stat"><div class="val">{s['difficulty']}</div><div class="lbl">Dificultad actual</div></div>
    <div class="sidebar-stat"><div class="val">{users}</div><div class="lbl">Usuarios activos</div></div>
    """, unsafe_allow_html=True)
    st.markdown("""
    <div style='padding:16px 12px 0'>
        <div style='font-size:11px;color:#4B4F68;text-transform:uppercase;letter-spacing:1px;margin-bottom:8px;font-weight:600'>Equipo</div>
        <div class="team-tag">👤 Cesar Cascabita</div>
        <div class="team-tag">👤 Daniel Nova</div>
        <div style='font-size:10px;color:#4B4F68;margin-top:10px'>Universidad ECCI · 5to Semestre</div>
    </div>
    """, unsafe_allow_html=True)
 
# ── Dashboard ─────────────────────────────────────────────────────────────────
if "Dashboard" in page:
    st.markdown('<div class="page-header"><h2>Dashboard</h2><p>Vista general del estado de la blockchain en tiempo real</p></div>', unsafe_allow_html=True)
    chain = bc.chain
    is_valid, _, _ = bc.audit()
    sb = '<span class="badge badge-ok">✓ Íntegra</span>' if is_valid else '<span class="badge badge-error">✗ Alerta</span>'
    st.markdown(f"""
    <div class="metric-grid">
        <div class="metric-card"><span class="icon">📦</span><div class="num">{len(chain)}</div><div class="label">Bloques totales</div></div>
        <div class="metric-card"><span class="icon">⛏️</span><div class="num">{bc.difficulty}</div><div class="label">Dificultad</div></div>
        <div class="metric-card"><span class="icon">👥</span><div class="num">{users}</div><div class="label">Usuarios</div></div>
        <div class="metric-card"><span class="icon">🛡️</span><div class="num" style="font-size:18px;margin-top:6px">{sb}</div><div class="label">Integridad</div></div>
    </div>
    """, unsafe_allow_html=True)
 
    if len(chain) > 1:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=list(range(len(chain))), y=[b.nonce for b in chain],
            mode="lines+markers", line=dict(color="#5B6EF5",width=2.5,shape="spline"),
            marker=dict(color="#9B5CF6",size=7,line=dict(color="#5B6EF5",width=2)),
            fill="tozeroy", fillcolor="rgba(91,110,245,0.08)"))
        fig.update_layout(paper_bgcolor="#13141A", plot_bgcolor="#13141A",
            font=dict(color="#8B8FA8",family="DM Sans"),
            title=dict(text="Esfuerzo de minado por bloque",font=dict(color="#F0EEE9",size=15,family="Syne")),
            xaxis=dict(title="Bloque",gridcolor="#1E2030",linecolor="#1E2030",tickfont=dict(color="#6B6F85")),
            yaxis=dict(title="Nonce",gridcolor="#1E2030",linecolor="#1E2030",tickfont=dict(color="#6B6F85")),
            margin=dict(l=40,r=20,t=50,b=40), height=280)
        st.plotly_chart(fig, use_container_width=True)
 
        uc = {}
        for b in chain[1:]:
            if isinstance(b.data,dict):
                u=b.data.get("op","?"); uc[u]=uc.get(u,0)+1
        if uc:
            fig2 = go.Figure(go.Bar(x=list(uc.keys()),y=list(uc.values()),
                marker_color=["#5B6EF5","#9B5CF6","#22C55E","#F59E0B","#EF4444"][:len(uc)],marker_line_width=0))
            fig2.update_layout(paper_bgcolor="#13141A",plot_bgcolor="#13141A",
                font=dict(color="#8B8FA8",family="DM Sans"),
                title=dict(text="Registros por usuario",font=dict(color="#F0EEE9",size=15,family="Syne")),
                xaxis=dict(gridcolor="#1E2030",linecolor="#1E2030",tickfont=dict(color="#6B6F85")),
                yaxis=dict(gridcolor="#1E2030",linecolor="#1E2030",tickfont=dict(color="#6B6F85")),
                margin=dict(l=40,r=20,t=50,b=40), height=250)
            st.plotly_chart(fig2, use_container_width=True)
 
    st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
    st.markdown('<div style="font-family:Syne,sans-serif;font-size:16px;font-weight:700;color:#F0EEE9;margin-bottom:14px">Actividad reciente</div>', unsafe_allow_html=True)
    for b in reversed(chain[-5:]):
        u = b.data.get("op","Sistema") if isinstance(b.data,dict) else "Sistema"
        a = b.data.get("ev",str(b.data)) if isinstance(b.data,dict) else str(b.data)
        css = "genesis" if b.index==0 else "valid"
        st.markdown(f"""
        <div class="block-card {css}">
            <div class="block-index">Bloque #{b.index}</div>
            <div class="block-user">{u}</div>
            <div class="block-action">{a}</div>
            <div class="block-hash">{b.hash}</div>
            <div class="block-meta"><span><strong>Nonce:</strong> {b.nonce}</span><span><strong>Timestamp:</strong> {b.timestamp[:19].replace('T',' ')}</span></div>
        </div>
        """, unsafe_allow_html=True)
 
# ── Explorador ────────────────────────────────────────────────────────────────
elif "Explorador" in page:
    st.markdown('<div class="page-header"><h2>Explorador de Bloques</h2><p>Inspecciona cada bloque con todos sus detalles</p></div>', unsafe_allow_html=True)
    search = st.text_input("🔍  Buscar por usuario, acción o hash...", placeholder="Escribe para filtrar...")
    for b in reversed(bc.chain):
        u = b.data.get("op","—") if isinstance(b.data,dict) else "Sistema"
        a = b.data.get("ev","—") if isinstance(b.data,dict) else str(b.data)
        if search and search.lower() not in f"{u} {a} {b.hash}".lower(): continue
        ok = b.calculate_hash()==b.hash
        badge = '<span class="badge badge-blue">génesis</span>' if b.index==0 else ('<span class="badge badge-ok">✓ válido</span>' if ok else '<span class="badge badge-error">✗ alterado</span>')
        with st.expander(f"#{b.index:03d}  —  {u}  →  {a[:40]}"):
            c1,c2 = st.columns(2)
            with c1:
                st.markdown(f"**Estado:** {badge}", unsafe_allow_html=True)
                st.markdown(f"**Índice:** `{b.index}` | **Nonce:** `{b.nonce}`")
                st.markdown(f"**Timestamp:** `{b.timestamp}`")
            with c2:
                st.markdown("**Hash:**"); st.code(b.hash, language="text")
                st.markdown("**Hash anterior:**"); st.code(b.previous_hash, language="text")
 
# ── Nuevo Registro ────────────────────────────────────────────────────────────
elif "Nuevo" in page:
    st.markdown('<div class="page-header"><h2>Nuevo Registro</h2><p>El dato quedará sellado criptográficamente e inmutable en la cadena</p></div>', unsafe_allow_html=True)
    c1,c2 = st.columns([2,1])
    with c1:
        with st.form("form_nuevo"):
            user   = st.text_input("👤  Responsable", placeholder="Ej: Cesar Cascabita")
            action = st.text_area("📝  Acción", placeholder="Ej: Modificó configuración del servidor", height=110)
            sub    = st.form_submit_button("⛏️  Minar y registrar")
        if sub:
            if not user.strip() or not action.strip():
                st.markdown('<div class="alert alert-danger">⚠️ El nombre y la acción son obligatorios.</div>', unsafe_allow_html=True)
            else:
                with st.spinner("Minando bloque..."):
                    block = bc.add_block(user, action)
                st.markdown(f'<div class="alert alert-success">✅ Bloque <strong>#{block.index}</strong> registrado exitosamente</div>', unsafe_allow_html=True)
                st.code(f"Hash:  {block.hash}\nNonce: {block.nonce}", language="text")
    with c2:
        st.markdown("""
        <div style='background:#13141A;border:1px solid #1E2030;border-radius:14px;padding:20px;margin-top:28px'>
            <div style='font-family:Syne,sans-serif;font-size:14px;font-weight:700;color:#F0EEE9;margin-bottom:12px'>¿Qué pasa al registrar?</div>
            <div style='font-size:12px;color:#6B6F85;line-height:2'>
                1. Los datos se convierten a JSON<br>
                2. Se calcula el hash SHA-256<br>
                3. El sistema busca un nonce válido<br>
                4. El bloque queda sellado<br>
                5. Se guarda en SQLite
            </div>
        </div>
        """, unsafe_allow_html=True)
 
# ── Auditoría ─────────────────────────────────────────────────────────────────
elif "Auditoría" in page:
    st.markdown('<div class="page-header"><h2>Auditoría de Integridad</h2><p>Verifica que ningún bloque ha sido alterado desde su creación</p></div>', unsafe_allow_html=True)
    if st.button("🔍  Ejecutar auditoría completa"):
        with st.spinner("Analizando..."):
            is_valid, corrupt_idx, message = bc.audit()
        cls = "alert-success" if is_valid else "alert-danger"
        icon = "✅" if is_valid else "❌"
        st.markdown(f'<div class="alert {cls}">{icon} {message}</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
        st.markdown('<div style="font-family:Syne,sans-serif;font-size:16px;font-weight:700;color:#F0EEE9;margin-bottom:14px">Estado por bloque</div>', unsafe_allow_html=True)
        for b in bc.chain:
            ok = b.calculate_hash()==b.hash
            badge = '<span class="badge badge-ok">✓ OK</span>' if ok else '<span class="badge badge-error">✗ ALTERADO</span>'
            st.markdown(f'<div class="audit-row"><span class="audit-idx">#{b.index:03d}</span><span class="audit-hash">{b.hash}</span>{badge}</div>', unsafe_allow_html=True)
 
# ── Reporte PDF ───────────────────────────────────────────────────────────────
elif "PDF" in page:
    st.markdown('<div class="page-header"><h2>Reporte PDF</h2><p>Genera un documento oficial con el estado completo de la cadena</p></div>', unsafe_allow_html=True)
    c1,c2 = st.columns([1,1])
    with c1:
        st.markdown("""
        <div style='background:#13141A;border:1px solid #1E2030;border-radius:14px;padding:20px'>
            <div style='font-family:Syne,sans-serif;font-size:14px;font-weight:700;color:#F0EEE9;margin-bottom:12px'>El reporte incluye</div>
            <div style='font-size:13px;color:#8B8FA8;line-height:2'>
                ✓ Metadata del sistema<br>✓ Resultado de auditoría<br>
                ✓ Tabla de todos los bloques<br>✓ Hash y estado por bloque<br>✓ Timestamp de generación
            </div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
        if st.button("📥  Generar y descargar PDF"):
            try:
                from reports.pdf_report import generate_audit_report
                with st.spinner("Generando PDF..."):
                    path = generate_audit_report(bc, output_dir="reports/output")
                with open(path,"rb") as f:
                    st.download_button("⬇️  Descargar reporte", data=f,
                        file_name=os.path.basename(path), mime="application/pdf")
                st.markdown('<div class="alert alert-success">✅ PDF generado exitosamente</div>', unsafe_allow_html=True)
            except ImportError:
                st.markdown('<div class="alert alert-danger">Instala reportlab: pip install reportlab</div>', unsafe_allow_html=True)
            except Exception as e:
                st.markdown(f'<div class="alert alert-danger">Error: {e}</div>', unsafe_allow_html=True)