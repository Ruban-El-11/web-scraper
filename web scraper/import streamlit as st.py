import streamlit as st
import requests
from bs4 import BeautifulSoup
import pandas as pd
import sqlite3
import matplotlib.pyplot as plt

# --------------------------
# PAGE CONFIG
# --------------------------
st.set_page_config(
    page_title="Web Intelligence Dashboard",
    page_icon="🌐",
    layout="wide"
)

# --------------------------
# CUSTOM CSS
# --------------------------
st.markdown("""
<style>
.big-title{
    font-size:50px;
    font-weight:bold;
    color:#4CAF50;
}
</style>
""", unsafe_allow_html=True)

# --------------------------
# DATABASE
# --------------------------
conn = sqlite3.connect("scraper.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS books(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    price TEXT
)
""")

conn.commit()

# --------------------------
# SCRAPER FUNCTION
# --------------------------
def scrape_books():

    url = "https://books.toscrape.com/"

    response = requests.get(url)
    soup = BeautifulSoup(response.text, "html.parser")

    books = []

    for book in soup.find_all("article", class_="product_pod"):

        title = book.h3.a["title"]
        price = book.find("p", class_="price_color").text

        books.append([title, price])

        cursor.execute(
            "INSERT INTO books(title, price) VALUES (?, ?)",
            (title, price)
        )

    conn.commit()

    return books

# --------------------------
# HEADER
# --------------------------
st.markdown(
    '<p class="big-title">🌐 Web Intelligence Dashboard</p>',
    unsafe_allow_html=True
)

st.write("Professional Web Scraper using Python")

# --------------------------
# SIDEBAR
# --------------------------
menu = st.sidebar.selectbox(
    "Navigation",
    ["Dashboard", "Scrape Data", "Analytics"]
)

# --------------------------
# DASHBOARD
# --------------------------
if menu == "Dashboard":

    df = pd.read_sql_query(
        "SELECT * FROM books",
        conn
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "📚 Books",
        len(df)
    )

    col2.metric(
        "💾 Records",
        len(df)
    )

    col3.metric(
        "🟢 Status",
        "Active"
    )

    st.divider()

    search = st.text_input(
        "🔍 Search Book"
    )

    if search:
        df = df[
            df["title"].str.contains(
                search,
                case=False,
                na=False
            )
        ]

    st.dataframe(
        df,
        width="stretch"
    )

# --------------------------
# SCRAPE DATA
# --------------------------
elif menu == "Scrape Data":

    st.subheader("🚀 Collect Data")

    if st.button("Start Scraping"):

        data = scrape_books()

        st.success(
            f"{len(data)} Records Scraped Successfully!"
        )

# --------------------------
# ANALYTICS
# --------------------------
elif menu == "Analytics":

    df = pd.read_sql_query(
        "SELECT * FROM books",
        conn
    )

    if len(df) > 0:

        st.subheader("📊 Analytics Dashboard")

        chart_data = pd.DataFrame({
            "Records": [len(df)]
        })

        st.bar_chart(chart_data)

        fig, ax = plt.subplots()

        ax.bar(
            ["Books"],
            [len(df)]
        )

        ax.set_title(
            "Total Scraped Books"
        )

        st.pyplot(fig)

    else:

        st.warning(
            "No Data Available. Scrape First."
        )

# --------------------------
# DOWNLOAD SECTION
# --------------------------
df = pd.read_sql_query(
    "SELECT * FROM books",
    conn
)

if len(df) > 0:

    st.divider()

    st.success("✅ Data Available")

    csv = df.to_csv(
        index=False
    ).encode()

    st.download_button(
        "📥 Download CSV Report",
        csv,
        "web_scraper_report.csv",
        "text/csv"
    )