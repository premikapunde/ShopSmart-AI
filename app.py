
import sqlite3
import streamlit as st
import pandas as pd
import re
from datetime import datetime

# PAGE CONFIGURATION
st.set_page_config(
    page_title="ShopSmart AI",
    page_icon="🛍️",
    layout="wide"
)

# PRODUCT DATABASE
products = {
    "Product": [
        "Nike Running Shoes",
        "Adidas Sports Shoes",
        "Puma Sneakers",
        "Campus Walking Shoes",
        "Samsung Headphones",
        "Boat Wireless Earbuds",
        "Sony Headphones",
        "Smart Watch",
        "Leather Handbag",
        "Travel Backpack"
    ],
    "Category": [
        "Shoes", "Shoes", "Shoes", "Shoes",
        "Electronics", "Electronics", "Electronics",
        "Electronics", "Fashion", "Fashion"
    ],
    "Price": [
        1800, 1500, 1200, 900, 1800,
        999, 2500, 1999, 1500, 1100
    ],
    "Rating": [
        4.5, 4.3, 4.2, 4.0, 4.4,
        4.1, 4.8, 4.3, 4.2, 4.0
    ]
}

df = pd.DataFrame(products)

# PRODUCT IMAGES
product_images = {
    "Nike Running Shoes":
        "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=600",
    "Adidas Sports Shoes":
        "https://images.unsplash.com/photo-1515955656352-a1fa3ffcd111?w=600",
    "Puma Sneakers":
        "https://images.unsplash.com/photo-1495555961986-6d4c1ecb7be3?w=600",
    "Campus Walking Shoes":
        "https://images.unsplash.com/photo-1460353581641-37baddab0fa2?w=600",
    "Samsung Headphones":
        "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=600",
    "Boat Wireless Earbuds":
        "https://images.unsplash.com/photo-1606220945770-b5b6c2c55bf1?w=600",
    "Sony Headphones":
        "https://images.unsplash.com/photo-1546435770-a3e426bf472b?w=600",
    "Smart Watch":
        "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=600",
    "Leather Handbag":
        "https://images.unsplash.com/photo-1584917865442-de89df76afd3?w=600",
    "Travel Backpack":
        "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=600"
}

# SQLITE DATABASE
conn = sqlite3.connect(
    "shopsmart.db",
    check_same_thread=False
)

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS wishlist (
    product TEXT PRIMARY KEY
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS search_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT,
    mode TEXT,
    search TEXT
)
""")

conn.commit()

# INITIALIZE SESSION STATE
if "wishlist" not in st.session_state:
    cursor.execute("SELECT product FROM wishlist")
    st.session_state.wishlist = [
        row[0] for row in cursor.fetchall()
    ]

if "search_history" not in st.session_state:
    cursor.execute("""
        SELECT date, mode, search
        FROM search_history
        ORDER BY id DESC
        LIMIT 20
    """)
    rows = cursor.fetchall()

    st.session_state.search_history = [
        {
            "Date": row[0],
            "Mode": row[1],
            "Search": row[2]
        }
        for row in rows
    ]

st.session_state.setdefault("standard_results", [])
st.session_state.setdefault("ai_results", [])

# SAVE SEARCH HISTORY
def add_to_history(mode, query):
    date = datetime.now().strftime("%d-%m-%Y %H:%M")

    cursor.execute("""
        INSERT INTO search_history (date, mode, search)
        VALUES (?, ?, ?)
    """, (date, mode, query))

    conn.commit()

    cursor.execute("""
        SELECT date, mode, search
        FROM search_history
        ORDER BY id DESC
        LIMIT 20
    """)

    rows = cursor.fetchall()

    st.session_state.search_history = [
        {
            "Date": row[0],
            "Mode": row[1],
            "Search": row[2]
        }
        for row in rows
    ]

# ADD TO WISHLIST
def add_to_wishlist(product_name):
    cursor.execute("""
        INSERT OR IGNORE INTO wishlist (product)
        VALUES (?)
    """, (product_name,))

    conn.commit()

    cursor.execute("SELECT product FROM wishlist")

    st.session_state.wishlist = [
        row[0] for row in cursor.fetchall()
    ]

# REMOVE FROM WISHLIST
def remove_from_wishlist(product_name):
    cursor.execute(
        "DELETE FROM wishlist WHERE product = ?",
        (product_name,)
    )

    conn.commit()

    cursor.execute("SELECT product FROM wishlist")

    st.session_state.wishlist = [
        row[0] for row in cursor.fetchall()
    ]

# CLEAR SEARCH HISTORY
def clear_search_history():
    cursor.execute("DELETE FROM search_history")
    conn.commit()

    st.session_state.search_history = []

# DISPLAY PRODUCT CARDS
def show_product_cards(result, prefix):

    if not result:
        st.info("No products available.")
        return

    for start in range(0, len(result), 2):

        cols = st.columns(2)

        for col, product_name in zip(
            cols, result[start:start + 2]
        ):

            product = df[
                df["Product"] == product_name
            ].iloc[0]

            with col:
                with st.container(border=True):

                    st.image(
                        product_images[product_name],
                        width="stretch"
                    )

                    st.subheader(product_name)

                    st.markdown(
                        f"### ₹{product['Price']}"
                    )

                    st.write(
                        f"⭐ Rating: {product['Rating']}/5"
                    )

                    st.caption(
                        f"Category: {product['Category']}"
                    )

                    if product_name in st.session_state.wishlist:
                        st.success("❤️ Added to Wishlist")

                    else:
                        if st.button(
                            "❤️ Add to Wishlist",
                            key=f"{prefix}_{product_name}"
                        ):
                            add_to_wishlist(product_name)
                            st.rerun()

# WEBSITE HEADING
st.title("🛍️ ShopSmart AI")

st.subheader(
    "Your Personal AI Shopping Assistant"
)

st.write(
    "Find the best products according to your "
    "budget, category and preferences."
)

st.divider()

# FEATURE 1: PRODUCT SEARCH
st.header("🔍 Find Your Products")

category = st.selectbox(
    "Select Product Category",
    ["Shoes", "Electronics", "Fashion"]
)

budget = st.number_input(
    "Enter Your Budget (₹)",
    min_value=100,
    max_value=100000,
    value=2000
)

min_rating = st.slider(
    "Minimum Product Rating",
    1.0, 5.0, 4.0, 0.1
)

search_query = st.text_input(
    "Search Your Product",
    placeholder="Example: handbag, shoes, watch...",
    key="product_search"
)

if st.button("Find Best Products 🚀"):

    result = df[
        (df["Category"] == category) &
        (df["Price"] <= budget) &
        (df["Rating"] >= min_rating)
    ]

    if search_query.strip():
        result = result[
            result["Product"].str.contains(
                search_query.strip(),
                case=False,
                na=False
            )
        ]

    result = result.sort_values(
        by="Rating",
        ascending=False
    )

    st.session_state.standard_results = (
        result["Product"].tolist()
    )

    add_to_history(
        "Product Search",
        search_query.strip() or category
    )

if st.session_state.standard_results:

    st.success("Here are your recommendations!")

    st.subheader("🛍️ Recommended Products")

    show_product_cards(
        st.session_state.standard_results,
        "standard"
    )

elif st.session_state.standard_results == []:
    pass

# FEATURE 2: AI SHOPPING ASSISTANT
st.divider()

st.header("💬 Ask ShopSmart AI")

st.write(
    "Tell me what you want to buy in simple English."
)

user_request = st.text_area(
    "Your Shopping Requirement",
    placeholder=(
        "I need a stylish handbag under 2000 "
        "with rating above 4."
    )
)

if st.button("Ask ShopSmart AI 🤖"):

    if not user_request.strip():
        st.warning("Please enter your shopping requirement.")

    else:
        request = user_request.lower()

        # DETECT CATEGORY
        detected_category = None

        if any(word in request for word in
               ["handbag", "backpack", "bag"]):
            detected_category = "Fashion"

        elif any(word in request for word in
                 ["shoe", "shoes", "sneaker"]):
            detected_category = "Shoes"

        elif any(word in request for word in
                 ["headphone", "earbud", "watch"]):
            detected_category = "Electronics"

        # DETECT BUDGET
        budget_match = re.search(
            r"(?:under|below|within|less than|up to|upto|budget(?:\s+of)?)\s*₹?\s*([\d,]+)",
            request
        )

        user_budget = 100000

        if budget_match:
            user_budget = int(
                budget_match.group(1).replace(",", "")
            )

        # DETECT RATING
        rating_match = re.search(
            r"(?:rating|rated)\s*(?:above|over|at least)?\s*([1-5](?:\.\d+)?)",
            request
        )

        user_rating = 0

        if rating_match:
            user_rating = float(
                rating_match.group(1)
            )

        # DETECT PRODUCT KEYWORD
        keywords = [
            "handbag", "backpack", "shoes",
            "sneakers", "headphones",
            "earbuds", "watch"
        ]

        keyword = next(
            (word for word in keywords if word in request),
            None
        )

        # FILTER PRODUCTS
        ai_result = df[
            (df["Price"] <= user_budget) &
            (df["Rating"] >= user_rating)
        ]

        if detected_category:
            ai_result = ai_result[
                ai_result["Category"] == detected_category
            ]

        if keyword:
            ai_result = ai_result[
                ai_result["Product"].str.contains(
                    keyword,
                    case=False,
                    na=False
                )
            ]

        ai_result = ai_result.sort_values(
            by="Rating",
            ascending=False
        )

        st.session_state.ai_results = (
            ai_result["Product"].tolist()
        )

        add_to_history(
            "AI Assistant",
            user_request.strip()
        )

if st.session_state.ai_results:

    st.subheader("🤖 ShopSmart AI Results")

    st.success("I found products for you!")

    show_product_cards(
        st.session_state.ai_results,
        "ai"
    )

    best_name = st.session_state.ai_results[0]

    best = df[
        df["Product"] == best_name
    ].iloc[0]

    st.success(
        f"🏆 Best Pick: {best['Product']} "
        f"at ₹{best['Price']} "
        f"(Rating: {best['Rating']}/5)"
    )

# FEATURE 3: PRODUCT COMPARISON
st.divider()

st.header("⚖️ Product Comparison")

compare_products = st.multiselect(
    "Select products to compare (2 or more)",
    df["Product"].tolist(),
    key="compare_products"
)

if st.button("Compare Products 📊"):

    if len(compare_products) < 2:
        st.warning("Please select at least 2 products.")

    else:
        comparison = df[
            df["Product"].isin(compare_products)
        ].copy()

        comparison = comparison.sort_values(
            by="Rating",
            ascending=False
        )

        st.subheader("Comparison Results")

        st.dataframe(
            comparison,
            use_container_width=True,
            hide_index=True
        )

        cheapest = comparison.loc[
            comparison["Price"].idxmin()
        ]

        highest_rated = comparison.loc[
            comparison["Rating"].idxmax()
        ]

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "💰 Lowest Price",
                f"₹{cheapest['Price']}"
            )
            st.write(cheapest["Product"])

        with col2:
            st.metric(
                "⭐ Highest Rating",
                f"{highest_rated['Rating']}/5"
            )
            st.write(highest_rated["Product"])

# FEATURE 4: WISHLIST
st.divider()

st.header("❤️ My Wishlist")

if st.session_state.wishlist:

    st.success(
        f"You have {len(st.session_state.wishlist)} "
        "products in your Wishlist."
    )

    for name in list(st.session_state.wishlist):

        product = df[
            df["Product"] == name
        ].iloc[0]

        col1, col2, col3 = st.columns([3, 1, 1])

        with col1:
            st.write(f"❤️ **{name}**")

        with col2:
            st.write(f"₹{product['Price']}")

        with col3:
            if st.button(
                "Remove",
                key=f"remove_{name}"
            ):
                remove_from_wishlist(name)
                st.rerun()

else:
    st.info(
        "Your Wishlist is empty. Add some products!"
    )

# FEATURE 5: SEARCH HISTORY
st.divider()

st.header("🕒 Search History")

if st.session_state.search_history:

    history_df = pd.DataFrame(
        st.session_state.search_history
    )

    st.dataframe(
        history_df,
        use_container_width=True,
        hide_index=True
    )

    if st.button("Clear Search History 🗑️"):
        clear_search_history()
        st.rerun()

else:
    st.info("No search history available yet.")

# FOOTER
st.divider()

st.caption(
    "🛍️ ShopSmart AI | Smart Shopping Made Easy"
)
