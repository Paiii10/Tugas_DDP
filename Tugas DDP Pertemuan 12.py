import streamlit as st
import pandas as pd

st.title("Pengeluaran Bulanan")
st.write("(untuk file csvnya sudah saya di github)")
file = st.sidebar.file_uploader(
    "Unggah CSV", type="csv")

if file is not None:
    df = pd.read_csv(file)
    kategori = st.sidebar.selectbox(
        "" \
        "kategori", df["kategori"].unique())
    data = df[df["kategori"] == kategori]

    kol1, kol2 = st.columns(2)
    kol1.metric("Jumlah pengeluaran", len(data))
    rata = round(data["jumlah"].mean(), 1)
    kol2.metric("Rata-rata jumlah", rata)

    tab1, tab2 = st.tabs(["Tabel", "Grafik"])
    tab1.dataframe(data)
    tab2.bar_chart(data, x="tanggal", y="jumlah")
else:
    st.info("Unggah CSV: tanggal, kategori, jumlah")
