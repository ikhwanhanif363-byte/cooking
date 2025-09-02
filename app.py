import streamlit as st
import google.generativeai as genai
import os

# ==============================================================================
# KONFIGURASI APLIKASI STREAMLIT
# ==============================================================================

# Atur judul halaman web
st.set_page_config(
    page_title="Resep AI",
    page_icon="🍲",
    layout="centered"
)

# Atur judul utama dan deskripsi
st.title("👨‍🍳 Resep AI")
st.markdown("Halo! Saya adalah ahli masak yang siap membantu Anda menemukan berbagai resep masakan. Cukup berikan nama masakan yang Anda inginkan, saya akan berikan resepnya!")

# ==============================================================================
# PENGATURAN API KEY DAN MODEL
# ==============================================================================

# Mengambil API key dari Streamlit Secrets.
# Ini adalah cara paling aman untuk menyimpan API key di Streamlit Cloud.
# API_KEY = st.secrets["gemini_api_key"]
# Jika Anda menjalankan secara lokal, Anda bisa menggunakan variabel lingkungan (environment variable)
API_KEY = os.environ.get("GEMINI_API_KEY")

if not API_KEY:
    st.error("API Key Gemini tidak ditemukan. Harap atur API Key di Streamlit Secrets atau sebagai environment variable.")
    st.stop() # Hentikan eksekusi jika API Key tidak ada

# Nama model Gemini
MODEL_NAME = 'gemini-1.5-flash'

# Inisialisasi model
try:
    genai.configure(api_key=API_KEY)
    model = genai.GenerativeModel(
        MODEL_NAME,
        generation_config=genai.types.GenerationConfig(
            temperature=0.4,
            max_output_tokens=1024 # Tingkatkan batas token untuk resep yang lebih panjang
        )
    )
except Exception as e:
    st.error(f"Terjadi kesalahan saat menginisialisasi model Gemini: {e}")
    st.stop()

# ==============================================================================
# KONTEKS CHATBOT
# ==============================================================================

# Konteks awal untuk chatbot Anda.
# Saya mengubahnya menjadi instruksi yang lebih jelas dan ringkas.
# Instruksi ini akan selalu ada di awal setiap sesi chat.
SYSTEM_PROMPT = """
Kamu adalah ahli masak yang berpengetahuan luas. Tugasmu adalah menyediakan resep masakan yang lengkap dan terstruktur.
Setiap resep harus mencakup bagian-bagian berikut:
1.  **Judul Resep**: Nama masakan yang jelas.
2.  **Bahan-bahan**: Daftar bahan-bahan yang dibutuhkan, termasuk takaran. Gunakan format daftar (bullet points).
3.  **Langkah-langkah Memasak**: Panduan langkah demi langkah yang mudah diikuti. Gunakan format daftar (numbered list).

Pastikan resep yang diberikan akurat, mudah dipahami, dan langsung pada intinya.
"""

# ==============================================================================
# LOGIKA APLIKASI STREAMLIT
# ==============================================================================

# Inisialisasi riwayat chat di session state
if "messages" not in st.session_state:
    st.session_state.messages = []
    # Tambahkan prompt sistem ke riwayat
    st.session_state.messages.append({"role": "user", "parts": [SYSTEM_PROMPT]})
    st.session_state.messages.append({"role": "model", "parts": ["Baik! Saya siap membantu Anda menemukan resep masakan."] })

# Tampilkan pesan riwayat chat
for message in st.session_state.messages:
    if message["role"] != "system": # Jangan tampilkan prompt sistem
        with st.chat_message(message["role"]):
            st.markdown(message["parts"][0])

# Tangani input dari pengguna
if prompt := st.chat_input("Tulis nama masakan yang Anda cari..."):
    # Tampilkan pesan pengguna di antarmuka
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Tambahkan pesan pengguna ke riwayat
    st.session_state.messages.append({"role": "user", "parts": [prompt]})

    with st.spinner("Mencari resep..."):
        try:
            # Kirim pesan ke Gemini API
            # Riwayat chat sebelumnya sudah otomatis dikelola oleh model.start_chat()
            chat = model.start_chat(history=st.session_state.messages)
            response = chat.send_message(prompt)

            # Tampilkan respons dari Gemini
            if response and response.text:
                with st.chat_message("assistant"):
                    st.markdown(response.text)
                
                # Tambahkan respons Gemini ke riwayat
                st.session_state.messages.append({"role": "assistant", "parts": [response.text]})
            else:
                st.error("Maaf, saya tidak dapat menemukan resep untuk saat ini. Silakan coba lagi.")

        except Exception as e:
            st.error(f"Terjadi kesalahan: {e}")
            st.error("Kemungkinan penyebab: koneksi terputus, API key tidak valid, atau kuota habis.")
