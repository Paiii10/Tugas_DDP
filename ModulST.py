import base64
import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="Daily Outfit Matcher System",
    page_icon="Logoo.png",
    layout="wide"
)

def get_base64_image(image_path):
    with open(image_path, "rb") as img_file:
        return base64.b64encode(img_file.read()).decode()


img_base64 = get_base64_image("Logob.jpg")
st.markdown(
    f"""
    <style>
    [data-testid="stHeader"] {{
        background-image: url("data:Logob.jpg;base64,{img_base64}");
        background-repeat: no-repeat !important;
        background-size: contain;
        background-position: center;
        border-radius: 60px;
        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.06);
        margin-bottom: 60px;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

WARDROBE_DB = {
    "Atasan": [
        {"nama": "Kemeja Oxford Putih", "kategori": "Formal", "warna": "Putih", "hex": "#FFFFFF"},
        {"nama": "Blazer Navy Slim-Fit", "kategori": "Formal", "warna": "Navy", "hex": "#1B2A4A"},
        {"nama": "Kaos Polo Hitam", "kategori": "Smart Casual", "warna": "Hitam", "hex": "#1C1C1C"},
        {"nama": "Kemeja Flanel Kotak-Kotak", "kategori": "Casual", "warna": "Merah Marun", "hex": "#800000"},
        {"nama": "Kaos Oversized Krem", "kategori": "Casual", "warna": "Krem / Beige", "hex": "#E5D3B3"},
        {"nama": "Sweater Rajut Olive", "kategori": "Smart Casual", "warna": "Hijau Olive", "hex": "#556B2F"},
        {"nama": "Jersey Dry-Fit Abu", "kategori": "Sporty", "warna": "Abu-abu", "hex": "#808080"},
    ],
    "Bawahan": [
        {"nama": "Celana Bahan Hitam", "kategori": "Formal", "warna": "Hitam", "hex": "#1C1C1C"},
        {"nama": "Celana Chino Khaki", "kategori": "Smart Casual", "warna": "Khaki / Cokelat Muda", "hex": "#C3B091"},
        {"nama": "Celana Jeans Biru Tua", "kategori": "Casual", "warna": "Biru Denim", "hex": "#CFD6E0"},
        {"nama": "Celana Cargo Hijau Army", "kategori": "Casual", "warna": "Hijau Olive", "hex": "#556B2F"},
        {"nama": "Celana Training Hitam", "kategori": "Sporty", "warna": "Hitam", "hex": "#1C1C1C"},
    ],
    "Sepatu": [
        {"nama": "Sepatu Pantofel Kulit Cokelat", "kategori": "Formal", "warna": "Cokelat Tua", "hex": "#5C4033"},
        {"nama": "Loafers Hitam", "kategori": "Smart Casual", "warna": "Hitam", "hex": "#1C1C1C"},
        {"nama": "Sneakers Putih Minimalis", "kategori": "Casual", "warna": "Putih", "hex": "#FFFFFF"},
        {"nama": "Running Shoes Abu-Putih", "kategori": "Sporty", "warna": "Abu-abu", "hex": "#808080"},
    ]
}

# Warna Netral yang aman dipadukan dengan hampir semua warna
NEUTRAL_COLORS = {"Putih", "Hitam", "Abu-abu", "Navy", "Krem / Beige", "Khaki / Cokelat Muda"}

# Panduan Suasana Acara
OCCASION_GUIDE = {
    "🏢 Kerja / Meeting Kantor": {
        "kategori_ideal": ["Formal", "Smart Casual"],
        "suasana": "Profesional, rapi, dan berwibawa.",
        "tips": "Gunakan kombinasi warna netral seperti Putih, Navy, atau Hitam agar terlihat terpercaya.",
        "rekomendasi_set": ("Kemeja Oxford Putih", "Celana Bahan Hitam", "Sepatu Pantofel Kulit Cokelat")
    },
    "☕ Nongkrong / Kampus / Kasual": {
        "kategori_ideal": ["Casual", "Smart Casual"],
        "suasana": "Santai, nyaman, namun tetap stylish.",
        "tips": "Padukan warna bumi (earth tone) seperti Krem, Khaki, atau Olive dengan sneakers putih.",
        "rekomendasi_set": ("Kaos Oversized Krem", "Celana Jeans Biru Tua", "Sneakers Putih Minimalis")
    },
    "🍽️ Dinner / Kencan Malam": {
        "kategori_ideal": ["Smart Casual", "Formal"],
        "suasana": "Elegan, hangat, dan berkesan.",
        "tips": "Pilih warna gelap atau earth-tone untuk kesan dewasa dan rapi.",
        "rekomendasi_set": ("Kaos Polo Hitam", "Celana Chino Khaki", "Loafers Hitam")
    },
    "🏃 Olahraga / Aktivitas Luar": {
        "kategori_ideal": ["Sporty", "Casual"],
        "suasana": "Aktif, ringan, dan menyerap keringat.",
        "tips": "Prioritaskan bahan fleksibel dan sepatu dengan bantalan empuk.",
        "rekomendasi_set": ("Jersey Dry-Fit Abu", "Celana Training Hitam", "Running Shoes Abu-Putih")
    }
}

# Inisialisasi Session State untuk Lemari & OOTD Tersimpan
if "saved_outfits" not in st.session_state:
    st.session_state.saved_outfits = [
        {
            "nama_set": "Setelan Meeting Senin",
            "acara": "🏢 Kerja / Meeting Kantor",
            "atasan": "Kemeja Oxford Putih",
            "bawahan": "Celana Bahan Hitam",
            "sepatu": "Sepatu Pantofel Kulit Cokelat",
            "skor": 95
        }
    ]

# Fungsi Helper untuk Badge Kategori Warna-Warni
def get_category_badge(kategori):
    badge_colors = {
        "Formal": ":blue-badge[👔 Formal]",
        "Smart Casual": ":green-badge[✨ Smart Casual]",
        "Casual": ":orange-badge[👕 Casual]",
        "Sporty": ":red-badge[👟 Sporty]"
    }
    return badge_colors.get(kategori, f":gray-badge[{kategori}]")

# Fungsi Analisis Kecocokan Warna & Kategori
def evaluate_outfit(atasan, bawahan, sepatu, acara_pilihan):
    skor = 60
    catatan = []

    # 1. Cek Kecocokan dengan Suasana Acara
    ideal_cats = OCCASION_GUIDE[acara_pilihan]["kategori_ideal"]
    items = [atasan, bawahan, sepatu]
    cocok_acara = sum(1 for item in items if item["kategori"] in ideal_cats)

    if cocok_acara == 3:
        skor += 25
        catatan.append("✅ Semua item sangat sesuai dengan suasana acara.")
    elif cocok_acara == 2:
        skor += 10
        catatan.append("⚠️ Sebagian besar item cocok, namun ada 1 item yang sedikit keluar dari tema acara.")
    else:
        skor -= 15
        catatan.append("❌ Gaya pakaian kurang selaras dengan suasana acara yang dipilih.")

    # 2. Cek Harmoni Kombinasi Warna
    warna_set = {atasan["warna"], bawahan["warna"], sepatu["warna"]}
    non_neutral = [w for w in warna_set if w not in NEUTRAL_COLORS]

    if len(non_neutral) == 0:
        skor += 15
        catatan.append("🎨 **Palet Monokrom / Netral:** Kombinasi sangat aman, bersih, dan elegan.")
    elif len(non_neutral) == 1:
        skor += 15
        catatan.append(f"🎨 **Aksen Warna Tunggal ({non_neutral[0]}):** Seimbang karena dipadukan dengan warna netral.")
    else:
        skor -= 5
        catatan.append(f"🎨 **Tabrak Warna ({', '.join(non_neutral)}):** Terlalu banyak warna mencolok sekaligus, pertimbangkan mengganti salah satu ke warna netral.")

    return min(100, max(0, skor)), catatan

# --- SIDEBAR (NAVIGASI 4 HALAMAN) ---
st.logo("Logob.jpg", size="large")
with st.sidebar:
    st.title("Outfit Matcher")
    page = st.radio(
        "Menu Navigasi:",
        [
            "✨ Halaman Utama (Mix & Match)",
            "🎯 Rekomendasi Suasana Acara",
            "🎨 Panduan Kombinasi Warna",
            "🧥 Lemari & OOTD Tersimpan"
        ]
    )
    st.divider()
    st.metric("OOTD Tersimpan", f"{len(st.session_state.saved_outfits)} Set")

# ==========================================
# 1. HALAMAN UTAMA (MIX & MATCH OUTFIT)
# ==========================================
bg_base64 = get_base64_image("Bgg.jpg") 
st.markdown(
    f"""
    <style>
    /* --- A. BACKGROUND HALAMAN UTAMA --- */
    [data-testid="stAppViewContainer"] {{
        background-image: linear-gradient(rgba(255, 255, 255, 0.85), rgba(255, 255, 255, 0.85)),
                          url("data:Bgg.jpg;base64,{bg_base64}");
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat !important;
        background-attachment: fixed; 
    }}
    </style>
    """,
    unsafe_allow_html=True,
)
if page == "✨ Halaman Utama (Mix & Match)":
    st.title("Daily Outfit Matcher System")
    st.write("Padukan pakaian harian Anda, cek badge kategori, dan evaluasi keharmonisan warnanya.")

    # Pilih Suasana Acara Terlebih Dahulu
    acara = st.selectbox("Pilih Suasana / Tujuan Acara Hari Ini:", list(OCCASION_GUIDE.keys()))
    info_acara = OCCASION_GUIDE[acara]
    st.caption(f"**Suasana:** {info_acara['suasana']} | **Kategori Disarankan:** {', '.join(info_acara['kategori_ideal'])}")

    st.write("")
    col1, col2, col3 = st.columns(3)

    # Pilihan Atasan
    with col1:
        with st.container(border=True):
            st.subheader("👕 Atasan")
            nama_atasan = st.selectbox("Pilih Atasan:", [i["nama"] for i in WARDROBE_DB["Atasan"]])
            item_atasan = next(i for i in WARDROBE_DB["Atasan"] if i["nama"] == nama_atasan)
            st.markdown(get_category_badge(item_atasan["kategori"]))
            st.color_picker("Warna Atasan", item_atasan["hex"], disabled=True, key="cp_atasan")
            st.caption(f"Warna: **{item_atasan['warna']}**")

    # Pilihan Bawahan
    with col2:
        with st.container(border=True):
            st.subheader("👖 Bawahan")
            nama_bawahan = st.selectbox("Pilih Bawahan:", [i["nama"] for i in WARDROBE_DB["Bawahan"]])
            item_bawahan = next(i for i in WARDROBE_DB["Bawahan"] if i["nama"] == nama_bawahan)
            st.markdown(get_category_badge(item_bawahan["kategori"]))
            st.color_picker("Warna Bawahan", item_bawahan["hex"], disabled=True, key="cp_bawahan")
            st.caption(f"Warna: **{item_bawahan['warna']}**")

    # Pilihan Sepatu
    with col3:
        with st.container(border=True):
            st.subheader("👟 Sepatu")
            nama_sepatu = st.selectbox("Pilih Sepatu:", [i["nama"] for i in WARDROBE_DB["Sepatu"]])
            item_sepatu = next(i for i in WARDROBE_DB["Sepatu"] if i["nama"] == nama_sepatu)
            st.markdown(get_category_badge(item_sepatu["kategori"]))
            st.color_picker("Warna Sepatu", item_sepatu["hex"], disabled=True, key="cp_sepatu")
            st.caption(f"Warna: **{item_sepatu['warna']}**")

    # Hasil Evaluasi Kombinasi
    st.divider()
    skor, catatan_list = evaluate_outfit(item_atasan, item_bawahan, item_sepatu, acara)

    res_col1, res_col2 = st.columns([3, 1.2])
    with res_col1:
        st.subheader(f"📊 Skor Kecocokan Outfit: {skor}/100")
        st.progress(skor / 100)
        for c in catatan_list:
            st.write(c)

    with res_col2:
        with st.container(border=True):
            nama_ootd = st.text_input("Beri Nama Setelan:", placeholder="Misal: OOTD Jumat Santai")
            if st.button("💾 Simpan ke Lemari", type="primary", use_container_width=True):
                st.session_state.saved_outfits.insert(0, {
                    "nama_set": nama_ootd if nama_ootd else f"OOTD {datetime.now().strftime('%d %b')}",
                    "acara": acara,
                    "atasan": item_atasan["nama"],
                    "bawahan": item_bawahan["nama"],
                    "sepatu": item_sepatu["nama"],
                    "skor": skor
                })
                st.toast("Setelan outfit berhasil disimpan!")

# ==========================================
# 2. REKOMENDASI SUASANA ACARA
# ==========================================
elif page == "🎯 Rekomendasi Suasana Acara":
    st.title("🎯 Rekomendasi Outfit Berdasarkan Suasana Acara")
    st.write("Bingung mau pakai apa? Pilih suasana acara dan kondisi cuaca untuk mendapatkan rekomendasi instan.")

    col_c1, col_c2 = st.columns(2)
    with col_c1:
        pilih_suasana = st.selectbox("1. Apa acara Anda?", list(OCCASION_GUIDE.keys()), key="rec_acara")
    with col_c2:
        cuaca = st.radio("2. Bagaimana cuaca hari ini?", ["☀️ Cerah / Panas", "🌧️ Hujan / Dingin (AC Ruang)"], horizontal=True)

    guide = OCCASION_GUIDE[pilih_suasana]
    rec_atasan, rec_bawahan, rec_sepatu = guide["rekomendasi_set"]

    st.divider()
    with st.container(border=True):
        st.subheader(f"Rekomendasi Terbaik untuk {pilih_suasana}")
        st.write(f"**Vibe / Suasana:** {guide['suasana']}")
        
        # Badge kategori ideal
        badges_str = " ".join([get_category_badge(k) for k in guide["kategori_ideal"]])
        st.markdown(f"**Kategori Pakaian:** {badges_str}")

        st.write("")
        c1, c2, c3 = st.columns(3)
        c1.info(f"👕 **Atasan:**\n\n{rec_atasan}")
        c2.info(f"👖 **Bawahan:**\n\n{rec_bawahan}")
        c3.info(f"👟 **Sepatu:**\n\n{rec_sepatu}")

        # Tambahan saran cuaca
        if "Hujan" in cuaca:
            st.warning("🧥 **Saran Cuaca Dingin/Hujan:** Tambahkan *outer* seperti Blazer atau Sweater, dan hindari sepatu berbahan suede.")
        else:
            st.success("🕶️ **Saran Cuaca Cerah:** Gunakan bahan katun atau linen yang menyerap keringat.")

        st.caption(f"💡 **Tips Stylist:** {guide['tips']}")

# ==========================================
# 3. PANDUAN KOMBINASI WARNA
# ==========================================
elif page == "🎨 Panduan Kombinasi Warna":
    st.title("🎨 Panduan Kombinasi Warna Pakaian")
    st.write("Referensi palet warna yang selalu terlihat serasi dan mudah dipadukan.")

    palet_data = [
        {
            "Tema Palet": "Classic Monochrome",
            "Atasan": "Putih (#FFFFFF)",
            "Bawahan": "Hitam (#1C1C1C)",
            "Sepatu": "Putih / Hitam",
            "Kesan & Suasana": "Bersih, tegas, cocok untuk kantor maupun kasual."
        },
        {
            "Tema Palet": "Earth Tone Hangat",
            "Atasan": "Krem / Beige (#E5D3B3)",
            "Bawahan": "Hijau Olive (#556B2F)",
            "Sepatu": "Cokelat Tua / Putih",
            "Kesan & Suasana": "Kalem, estetik, cocok untuk nongkrong di kafe."
        },
        {
            "Tema Palet": "Smart Navy & Khaki",
            "Atasan": "Navy (#1B2A4A)",
            "Bawahan": "Khaki / Cokelat Muda (#C3B091)",
            "Sepatu": "Cokelat Tua",
            "Kesan & Suasana": "Dewasa, rapi tanpa terlihat kaku (Smart Casual)."
        },
        {
            "Tema Palet": "Bold Maroon Contrast",
            "Atasan": "Merah Marun (#800000)",
            "Bawahan": "Biru Denim (#2B4C7E)",
            "Sepatu": "Putih Minimalis",
            "Kesan & Suasana": "Berani, energik, cocok untuk acara santai akhir pekan."
        }
    ]

    st.dataframe(pd.DataFrame(palet_data), use_container_width=True, hide_index=True)

    st.divider()
    st.subheader("👁️ Pratinjau Visual Kombinasi Warna")
    p_col1, p_col2, p_col3 = st.columns(3)
    with p_col1:
        st.markdown("**1. Smart Navy & Khaki**")
        st.color_picker("Atasan Navy", "#1B2A4A", disabled=True, key="v1_a")
        st.color_picker("Bawahan Khaki", "#C3B091", disabled=True, key="v1_b")
    with p_col2:
        st.markdown("**2. Earth Tone Hangat**")
        st.color_picker("Atasan Krem", "#E5D3B3", disabled=True, key="v2_a")
        st.color_picker("Bawahan Olive", "#556B2F", disabled=True, key="v2_b")
    with p_col3:
        st.markdown("**3. Classic Monochrome**")
        st.color_picker("Atasan Putih", "#FFFFFF", disabled=True, key="v3_a")
        st.color_picker("Bawahan Hitam", "#1C1C1C", disabled=True, key="v3_b")

# ==========================================
# 4. LEMARI & OOTD TERSIMPAN
# ==========================================
elif page == "🧥 Lemari & OOTD Tersimpan":
    st.title("🧥 Lemari & Daftar OOTD Tersimpan")
    st.write("Kumpulan kombinasi pakaian favorit yang sudah Anda simpan.")

    if not st.session_state.saved_outfits:
        st.info("Belum ada setelan outfit yang disimpan. Buat kombinasi di Halaman Utama lalu klik 'Simpan ke Lemari'.")
    else:
        for idx, ootd in enumerate(st.session_state.saved_outfits):
            with st.container(border=True):
                c_info, c_skor, c_del = st.columns([4, 1.2, 0.5])
                with c_info:
                    st.markdown(f"### 👔 {ootd['nama_set']}")
                    st.caption(f"Tujuan: **{ootd['acara']}**")
                    st.write(f"👕 {ootd['atasan']}  •  👖 {ootd['bawahan']}  •  👟 {ootd['sepatu']}")
                with c_skor:
                    st.metric("Skor Match", f"{ootd['skor']}%")
                with c_del:
                    st.write("")
                    if st.button("🗑️", key=f"del_ootd_{idx}", help="Hapus setelan"):
                        st.session_state.saved_outfits.pop(idx)
                        st.rerun()