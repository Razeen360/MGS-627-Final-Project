import requests
import pandas as pd
import streamlit as st
import plotly.express as px


API_KEY = 'eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiJhYTdhODg1ZWIzNDlmNmU3NzE5Y2Y5YzM1OTZjMjlmYSIsIm5iZiI6MTc1NDU4NjAzOS44LCJzdWIiOiI2ODk0ZGJiN2M2ZWZiOTg1OTgwN2M3NDUiLCJzY29wZXMiOlsiYXBpX3JlYWQiXSwidmVyc2lvbiI6MX0.lMEQJb-83PyCY2ciHSna-vMfuqaRUmxfbu5T1sUhL4s'

def calculate_roi(budget,revenue):
    """
    Calculates the Return on Investment (ROI) as a percentage.
    This is a simple, repeatable process.
    """
    if budget == 0:
        return 0
    return ((revenue - budget)/ budget) * 100

def fetch_movie_details(api_key, movie_id):
    """
    Fetches detailed information for a single movie, including budget and revenue.
    """
    url = f"https://api.themoviedb.org/3/movie/{movie_id}"
    headers = {
        "accept": "application/json",
        "Authorization": f"Bearer {api_key}"
    }
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException:
        return None

st.title(" Movie Genre Profitability Dashboard")
st.write("A tool for studio excutives to analyze the financial performance of different movie genres.")

GENRE_OPTIONS = {
    "Action": 28,
    "Comedy": 35,
    "Horror": 27,
    "Science Fiction": 878,
    "Romance": 10749,
}

st.sidebar.header("Dashboard Options")
selected_genre_name = st.sidebar.selectbox("Select a Genre to Analyze:", options=GENRE_OPTIONS.keys())

if st.sidebar.button("Analyze Genre"):
    genre_id = GENRE_OPTIONS[selected_genre_name]

    with st.spinner(f"Fetching data for the {selected_genre_name} Genre..."):
        discover_url = f"https://api.themoviedb.org/3/discover/movie?with_genres={genre_id}&sort_by=popularity.desc"
        headers = {
            "accept": "application/json",
            "Authorization": f"Bearer {API_KEY}"
        }

        movie_list_response = requests.get(discover_url, headers=headers)

        if movie_list_response.status_code == 200:
            movie_list = movie_list_response.json().get('results', [])

            movie_data = []

            for movie in movie_list:
                details = fetch_movie_details(API_KEY, movie['id'])
                if details and details.get('budget',0) > 1000 and details.get('revenue',0) > 1000:
                    roi = calculate_roi(details.get('budget', 0), details.get('revenue', 0))
                    movie_data.append({
                        "Title": details['title'],
                        "Budget": details['budget'],
                        "Revenue": details['revenue'],
                        "ROI (%)": roi,
                        "Popularity": details['popularity']
                    })

            if movie_data:
                df = pd.DataFrame(movie_data)

                st.header(f"Financial Analysis for {selected_genre_name} Movies")

                average_roi = df['ROI (%)'].mean()
                st.metric(
                    label=f"Average Return on Investment (ROI) for {selected_genre_name}",
                    value=f"{average_roi:.2f}%"
                )

                st.subheader("Budget vs. Revenue Analysis")
                fig = px.scatter(
                    df,
                    x="Budget",
                    y="Revenue",
                    hover_data=["Title"],
                    title=f"Budget vs Revenue for {selected_genre_name} Movies",
                    labels={'Budget': 'Budget (in USD)', 'Revenue': 'Worldwide Revenue (in USD)'}
                )
                fig.update_traces(marker=dict(size=10, opacity=0.7))
                st.plotly_chart(fig)

                st.subheader("Detailed Movie Data")
                st.dataframe(df)
            else:
                st.error("Could not find sufficient financial data for movies in this genre")
        else:
            st.error("Failed to fetch movie list from the API. Please check your API key.")
else:
    st.info("Select a genre from the sidebar and click 'Analyze Genre' to begin.")

