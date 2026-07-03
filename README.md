# 📺 StreamPulse Analytics

> **End-to-End Big Data Pipeline** — Customer 360 & RFM Marketing cho nền tảng OTT/Truyền hình trực tuyến

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://python.org)
[![PySpark](https://img.shields.io/badge/PySpark-3.x-E25A1C?logo=apachespark&logoColor=white)](https://spark.apache.org)
[![SQL Server](https://img.shields.io/badge/SQL%20Server-streampulse__dw-CC2927?logo=microsoftsqlserver&logoColor=white)](https://microsoft.com/sql-server)
[![Streamlit](https://img.shields.io/badge/Streamlit-Web%20App-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io)
[![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-F2C811?logo=powerbi&logoColor=black)](https://powerbi.microsoft.com)
[![Vercel](https://img.shields.io/badge/Portfolio-Vercel-000000?logo=vercel&logoColor=white)](https://streampulse-analytics.vercel.app)

---

## 🔗 Live Demo

| Link | Mô tả |
|------|-------|
| 🌐 **[Portfolio Pitch](https://streampulse-analytics.vercel.app)** | 7-slide giới thiệu project cho nhà tuyển dụng |
| 📊 **[Power BI Dashboard](https://app.powerbi.com/view?r=eyJrIjoiODA1ODAxNGUtYzhmZC00ZjA0LWE4ZjgtNGFhODY3ZjA2MjZkIiwidCI6IjZhYzJhZDA2LTY5MmMtNDY2My1iN2FmLWE5ZmYyYTg2NmQwYyIsImMiOjEwfQ%3D%3D)** | Dashboard interactive — Executive Overview, Customer 360 |

---

## 🏗️ Kiến Trúc Pipeline

```
Raw Log (JSON/Parquet)
        │
        ▼
┌───────────────────┐     ┌───────────────────┐
│ ETL_log_content   │     │ ETL_log_search    │
│   (PySpark)       │     │   (PySpark)       │
│                   │     │                   │
│ • Pivot category  │     │ • Unicode UDF     │
│ • Activeness label│     │ • Window rank     │
│ • Clingness label │     │ • RFM ntile(5)    │
└────────┬──────────┘     └────────┬──────────┘
         │                         │
         ▼                         ▼
   fact_view              fact_search
   customer_profile  ───▶ customer_rfm
         │                         │
         └───────────┬─────────────┘
                     ▼
            SQL Server DWH
           (streampulse_dw)
                     │
          ┌──────────┴──────────┐
          ▼                     ▼
   Streamlit Web App      Power BI Dashboard
      (6 tabs)            (3 pages)
```

---

## 📊 Quy Mô Dữ Liệu

| Bảng | Rows | Mô tả |
|------|------|-------|
| `fact_view` | 39,807,135 | Log xem nội dung 30 ngày (T4/2022) |
| `fact_search` | 1,773,890 | Log tìm kiếm keyword (T6-T7/2022) |
| `customer_profile` | 1,920,545 | Customer 360: Most_Watch, Taste, Activeness, Clingness |
| `customer_rfm` | 1,920,545 | RFM score + segment (Champion → Lost) |

---

## 🛠️ Tech Stack

| Lớp | Công nghệ | Vai trò |
|-----|-----------|---------|
| Big Data Processing | PySpark 3.x | ETL phân tán JSON lồng nhau + Parquet phân vùng |
| Data Warehouse | SQL Server | Lưu trữ 4 bảng, JDBC connection |
| Web App | Streamlit + pymssql | 6-tab dashboard kết nối trực tiếp SQL Server |
| BI Dashboard | Power BI Service | 3-page report, publish to web, embed iframe |
| Deployment | Cloudflare Tunnel | Public URL cho Streamlit — không cần cloud server |
| Portfolio | Vercel (static HTML) | 7-slide pitch website |

---

## 📁 Cấu Trúc Project

```
StreamPulse Analytics/
├── notebooks/
│   ├── ETL_log_content.ipynb    # Chạy TRƯỚC — tạo fact_view + customer_profile
│   └── ETL_log_search.ipynb     # Chạy SAU — tạo fact_search + customer_rfm
├── app/
│   ├── app.py                   # Streamlit app (6 tabs)
│   └── requirements.txt
├── pitch/
│   ├── index.html               # Portfolio pitch website (deploy Vercel)
│   └── vercel.json
├── PowerBI_StreamPulse Analytics/
│   └── BI.pbix                  # Power BI Desktop file
└── README.md
```

> ⚠️ `log_data/` (raw JSON + Parquet) không được commit vào repo — quá nặng (~GB).

---

## 🚀 Cách Chạy

### 1. Yêu cầu
- WSL Ubuntu / Linux
- Java 11+ (cho PySpark)
- SQL Server đang chạy với database `streampulse_dw`
- Python 3.10+ với PySpark

### 2. Chạy ETL Pipeline

**Bắt buộc chạy đúng thứ tự:**

```bash
# Bước 1 — xử lý log_content → fact_view + customer_profile
jupyter notebook notebooks/ETL_log_content.ipynb
# Run All cells

# Bước 2 — xử lý log_search + RFM → fact_search + customer_rfm
jupyter notebook notebooks/ETL_log_search.ipynb
# Run All cells
```

### 3. Chạy Streamlit App

```bash
cd app
pip install -r requirements.txt
streamlit run app.py
```

### 4. Public URL (demo cho người khác)

```bash
# Terminal 2 — tạo public tunnel
cloudflared tunnel --url http://localhost:8501
# Copy link https://xxxx.trycloudflare.com
```

---

## 📈 Key Insights

- **Potential segment** chiếm phần lớn user base — cơ hội lớn để nurture lên Loyal
- **62% users** có Clingness = Very High (active >20 ngày/tháng)
- **Truyền hình chiếm 96%** tổng watch duration — content chủ lực của platform
- **Activeness High ↔ Clingness Very High** — correlation rất mạnh giữa tần suất và gắn kết
- log_content (T4) và log_search (T6-T7) cách nhau 2 tháng → cơ hội phân tích cross-period

---

## 👨‍💻 Tác Giả

**Phạm Minh Quí** — Data Engineering Student  
📧 quipm2301@gmail.com  
🔗 [GitHub](https://github.com/PhamMinhQui2301)
