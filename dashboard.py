import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from datetime import date, timedelta

st.set_page_config(
    page_title="Dashboard Analisa Saham",
    page_icon="📈",
    layout="wide"
)

st.title("📈 Dashboard Harga Saham")
st.markdown("""
Data pergerakan saham ditampilkan selama satu tahun terakhir (2024-2025).
Data diambil secara *real-time* menggunakan API Yahoo Finance.
""")
st.markdown("Nama: Alexander Kevin Setiawan")
st.markdown("NIM: 672024018")

st.sidebar.header("Konfigurasi")

ticker_symbol = st.sidebar.text_input("Masukkan nama saham", value="BBCA.JK").upper()

today = date.today()
start_date = today - timedelta(days=365)

st.sidebar.info(f"Menampilkan data dari: **{start_date}** sampai **{today}**")

def load_data(ticker):
    try:
        data = yf.download(ticker, start=start_date, end=today, progress=False)
        
        if isinstance(data.columns, pd.MultiIndex):
            data.columns = data.columns.get_level_values(0)
            
        data.reset_index(inplace=True)
        return data
    except Exception as e:
        st.error(f"Terjadi kesalahan saat memuat data: {e}")
        return None

data_load_state = st.text('Sedang memuat data...')
stock_data = load_data(ticker_symbol)
data_load_state.text('Data berhasil dimuat!')

if stock_data is not None and not stock_data.empty:
    
    if len(stock_data) >= 2:
        st.subheader(f"Ringkasan Saham: {ticker_symbol}")
        
        last_day = stock_data.iloc[-1]
        prev_day = stock_data.iloc[-2]
        
        current_price = float(last_day['Close'])
        prev_close = float(prev_day['Close'])
        
        price_change = current_price - prev_close
        percent_change = (price_change / prev_close) * 100
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Harga Penutupan Terakhir", f"{current_price:,.2f}")
        with col2:
            st.metric("Perubahan Harga", f"{price_change:,.2f}", f"{percent_change:.2f}%")
        with col3:
            st.metric("Volume Transaksi", f"{int(last_day['Volume']):,}")
        with col4:
            st.metric("Harga Tertinggi (1 Thn)", f"{float(stock_data['High'].max()):,.2f}")

        st.markdown("---")

        st.subheader("1. Tren Harga Penutupan (Line Chart)")
        fig_line = go.Figure()
        fig_line.add_trace(go.Scatter(
            x=stock_data['Date'], 
            y=stock_data['Close'], 
            mode='lines', 
            name='Close Price',
            line=dict(color='#00CC96', width=3)
        ))
        fig_line.update_layout(
            height=400,
            margin=dict(l=20, r=20, t=40, b=20),
            template="plotly_dark",
            hovermode="x unified"
        )
        st.plotly_chart(fig_line, use_container_width=True)

        col_g1, col_g2 = st.columns(2)

        with col_g1:
            st.subheader("2. Analisa Teknikal (Candlestick)")
            fig_candle = go.Figure()
            fig_candle.add_trace(go.Candlestick(
                x=stock_data['Date'],
                open=stock_data['Open'],
                high=stock_data['High'],
                low=stock_data['Low'],
                close=stock_data['Close'],
                name='OHLC'
            ))
            fig_candle.update_layout(
                height=350,
                margin=dict(l=20, r=20, t=40, b=20),
                template="plotly_dark",
                xaxis_rangeslider_visible=False 
            )
            st.plotly_chart(fig_candle, use_container_width=True)

        with col_g2:
            st.subheader("3. Grafik Area (Visualisasi Volume)")
            fig_area = go.Figure()
            fig_area.add_trace(go.Scatter(
                x=stock_data['Date'], 
                y=stock_data['Close'], 
                fill='tozeroy',
                mode='lines',
                line=dict(color='#AB63FA'),
                name='Harga'
            ))
            fig_area.update_layout(
                height=350,
                margin=dict(l=20, r=20, t=40, b=20),
                template="plotly_dark",
                hovermode="x unified"
            )
            st.plotly_chart(fig_area, use_container_width=True)

    else:
        st.warning("Data yang tersedia tidak cukup untuk menampilkan grafik (kurang dari 2 hari).")

else:
    st.error(f"Data tidak ditemukan untuk simbol '{ticker_symbol}'. Pastikan simbol benar atau koneksi internet stabil.")
    st.info("Tips: Gunakan kode .JK untuk saham Indonesia (contoh: BBCA.JK, TLKM.JK) atau kode biasa untuk saham US (contoh: AAPL, TSLA).")