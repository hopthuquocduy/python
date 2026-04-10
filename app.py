import streamlit as st
from main import download_links, run_watermark, download_thumb

st.set_page_config(page_title="ALL-IN-ONE TOOL", layout="wide")

st.title("🔥 ALL-IN-ONE TOOL (WEB)")

tab1, tab2, tab3 = st.tabs(["📥 Tải link", "🖼️ Watermark", "🔥 Tải theo ID"])

# ================= TAB 1 =================
with tab1:
    st.subheader("Tải ảnh từ link")

    links = st.text_area("Dán link", height=200)
    folder = st.text_input("Folder lưu (trên server)")

    if st.button("Tải ảnh"):
        kq = download_links(links, folder)
        st.success(kq)

# ================= TAB 2 =================
with tab2:
    st.subheader("Gắn watermark")

    wtm = st.text_input("Đường dẫn watermark PNG")
    inp = st.text_input("Folder ảnh")
    out = st.text_input("Folder output")

    if st.button("Gắn watermark"):
        kq = run_watermark(wtm, inp, out)
        st.success(kq)

# ================= TAB 3 =================
with tab3:
    st.subheader("Tải ảnh theo ID")

    site = st.selectbox("Chọn site", ["dmx", "tgdd"])
    ids = st.text_area("Nhập ID", height=200)
    folder = st.text_input("Folder lưu")

    if st.button("Download"):
        log = download_thumb(ids, site, folder)
        st.text_area("Log", log, height=300)