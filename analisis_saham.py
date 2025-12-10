import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error
import plotly.graph_objs as go
from datetime import date, timedelta

# --- Konfigurasi Halaman ---
st.set_page_config(page_title="Prediksi Saham Simpel", layout="wide")

st.title("📈 Dashboard Prediksi Saham (Linear Regression)")
st.markdown("Aplikasi simpel untuk memprediksi tren harga saham menggunakan Machine Learning.")

# --- Sidebar Input ---
st.sidebar.header("Konfigurasi")
stock_code = st.sidebar.text_input("Kode Saham (Yahoo Finance)", value="BBCA.JK")
start_date = st.sidebar.date_input("Tanggal Mulai Data", value=pd.to_datetime("2020-01-01"))
end_date = st.sidebar.date_input("Tanggal Akhir Data", value=date.today())
future_days = st.sidebar.slider("Prediksi Hari ke Depan", 1, 365, 30)

# --- Fungsi Load Data ---
@st.cache_data
def load_data(ticker, start, end):
    try:
        # Download data
        data = yf.download(ticker, start=start, end=end)
        
        # Cek jika data kosong
        if data.empty:
            return None
        
        # --- PERBAIKAN PENTING UNTUK YFINANCE TERBARU ---
        # Kadang yfinance mengembalikan MultiIndex (Price, Ticker). Kita ratakan kolomnya.
        if isinstance(data.columns, pd.MultiIndex):
            data.columns = data.columns.get_level_values(0)
            
        data.reset_index(inplace=True)
        return data
    except Exception as e:
        st.error(f"Terjadi kesalahan saat mengambil data: {e}")
        return None

# --- Main Program ---
data = load_data(stock_code, start_date, end_date)

if data is None or data.empty:
    st.warning(f"Data tidak ditemukan untuk kode: {stock_code}. Pastikan kode benar (contoh: BBCA.JK, TLKM.JK, GOOGLE).")
elif len(data) < 10:
    st.error("Data terlalu sedikit untuk melakukan prediksi. Harap perlebar rentang tanggal.")
else:
    # --- Tampilkan Data Mentah ---
    st.subheader(f"Data Historis: {stock_code}")
    st.dataframe(data.tail())

    # --- Persiapan Data untuk ML (Preprocessing) ---
    try:
        # Linear Regression butuh input numerik. Kita ubah Tanggal menjadi angka ordinal.
        # Kita buat kolom baru agar tidak merusak data asli
        df_model = data.copy()
        df_model['Date_Ordinal'] = pd.to_datetime(df_model['Date']).map(pd.Timestamp.toordinal)
        
        # X = Fitur (Tanggal dalam angka), y = Target (Harga Close)
        X = df_model[['Date_Ordinal']]
        y = df_model['Close']

        # Pastikan tidak ada NaN
        if y.isnull().values.any():
            st.warning("Data mengandung nilai kosong (NaN), sedang dibersihkan...")
            df_model = df_model.dropna(subset=['Close'])
            X = df_model[['Date_Ordinal']]
            y = df_model['Close']

        # Split Data (80% latih, 20% uji)
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=False)

        # --- Training Model ---
        model = LinearRegression()
        model.fit(X_train, y_train)
        
        # Prediksi pada data test
        y_pred_test = model.predict(X_test)

        # --- Evaluasi Model ---
        mse = mean_squared_error(y_test, y_pred_test)
        rmse = np.sqrt(mse)
        
        # Ambil harga terakhir (handling format series/scalar)
        last_price = data['Close'].iloc[-1]
        if isinstance(last_price, pd.Series):
            last_price = last_price.values[0]

        col1, col2 = st.columns(2)
        col1.metric("Model RMSE (Tingkat Error)", f"{rmse:.2f}", help="Semakin kecil semakin akurat")
        col2.metric("Data Terakhir (Close)", f"{float(last_price):.2f}")

        # --- Prediksi Masa Depan ---
        # Buat tanggal masa depan
        last_date = data['Date'].iloc[-1]
        future_dates = pd.date_range(start=last_date + timedelta(days=1), periods=future_days)
        
        # Ubah ke ordinal untuk prediksi
        future_ordinal = future_dates.map(pd.Timestamp.toordinal).to_numpy().reshape(-1, 1)
        
        # Prediksi harga masa depan
        future_pred = model.predict(future_ordinal)
        
        # Buat DataFrame hasil prediksi
        future_df = pd.DataFrame({
            'Date': future_dates,
            'Predicted_Close': future_pred
        })

        # --- Visualisasi dengan Plotly ---
        st.subheader("Grafik Prediksi vs Aktual")
        
        fig = go.Figure()
        
        # Plot Data Asli
        fig.add_trace(go.Scatter(x=data['Date'], y=data['Close'], mode='lines', name='Harga Aktual'))
        
        # Plot Garis Regresi (Trendline pada data latih+uji)
        all_pred = model.predict(X)
        fig.add_trace(go.Scatter(x=data['Date'], y=all_pred, mode='lines', name='Garis Tren (Model)', line=dict(dash='dash', color='gray')))
        
        # Plot Prediksi Masa Depan
        fig.add_trace(go.Scatter(x=future_df['Date'], y=future_df['Predicted_Close'], mode='lines', name='Prediksi Masa Depan', line=dict(color='red')))

        fig.update_layout(title=f'Prediksi Harga Saham {stock_code}', xaxis_title='Tanggal', yaxis_title='Harga', hovermode="x unified")
        st.plotly_chart(fig, use_container_width=True)

        # Tampilkan tabel prediksi
        with st.expander("Lihat Detail Angka Prediksi"):
            st.write(future_df)

    except Exception as e:
        st.error(f"Terjadi kesalahan saat pemrosesan data: {e}")