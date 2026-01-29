import streamlit as st
import httpx
import base64

st.set_page_config(page_title="Inventario IA", layout="wide")
st.title("📦 Sistema de Inventario Inteligente")

URL_GRAPHQL = "http://localhost:8000/graphql"

def run_query(query: str, variables=None):
    try:
        with httpx.Client() as client:
            response = client.post(URL_GRAPHQL, json={"query": query, "variables": variables}, timeout=30.0)
            return response.json()
    except: return None

# --- ESTRUCTURA DE COLUMNAS ---
col_inv, col_cam = st.columns([1, 1.2])

with col_inv:
    st.header("📋 Inventario Actual")
    if st.button("🔄 Actualizar"):
        res = run_query("{ products { id name } }")
        if res and res.get("data"): st.table(res["data"]["products"])
        else: st.error("❌ No se pudo conectar con el servidor")

    st.header("➕ Registrar")
    with st.form("reg"):
        n = st.text_input("Nombre")
        if st.form_submit_button("Guardar") and n:
            run_query(f'mutation {{ addProduct(name: "{n}") {{ id }} }}')
            st.success("✅ Registrado")

with col_cam:
    st.header("📸 Detección por Cámara")
    foto = st.camera_input("Capturar")
    if foto:
        with st.spinner("🤖 Analizando..."):
            img_b64 = base64.b64encode(foto.getvalue()).decode()
            mut = "mutation ($img: String!) { analyzeImage(image: $img) }"
            res = run_query(mut, {"img": img_b64})
            if res and res.get("data"):
                st.info("💡 Respuesta del Agente")
                st.markdown(res["data"].get("analyzeImage", "Sin respuesta de IA."))
            else: st.error("Error al procesar la imagen. Verifica tu API Key.")

st.header("🤖 Asistente de Búsqueda")
b = st.text_input("¿Qué buscas hoy?")
if st.button("🔍 Analizar Frase") and b:
    res = run_query(f'query {{ searchIntelligent(query: "{b}") }}')
    
    # SOLUCIÓN AL ERROR TypeError: 'NoneType' object is not subscriptable
    if res and res.get("data"):
        data = res.get("data")
        items = data.get("searchIntelligent")
        
        if items:
            for i in items: st.success(f"✅ Detectado: {i}")
        else:
            st.warning("No se identificaron productos en la frase.")
    else:
        st.error("Hubo un problema con la respuesta de la IA. Revisa tu API Key")