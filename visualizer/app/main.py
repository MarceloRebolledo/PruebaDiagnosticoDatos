from collections import Counter
import os

import altair as alt
import pandas as pd
import streamlit as st
from streamlit_autorefresh import st_autorefresh

from consumer import StreamConsumer

st.set_page_config(page_title="GitHub Method Word Ranking", layout="wide")


def bootstrap_state() -> None:
    if "consumer" not in st.session_state:
        st.session_state.consumer = StreamConsumer()
    if "counter" not in st.session_state:
        st.session_state.counter = Counter()
    if "last_id" not in st.session_state:
        st.session_state.last_id = "0-0"
    if "repos_processed" not in st.session_state:
        st.session_state.repos_processed = 0


def refresh_data() -> None:
    consumer = st.session_state.consumer
    last_id, counter, repos_processed = consumer.load_updates(st.session_state.last_id)
    st.session_state.last_id = last_id
    st.session_state.counter.update(counter)
    st.session_state.repos_processed += repos_processed


def build_chart(counter: Counter, limit: int) -> alt.Chart:
    rows = counter.most_common(limit)
    df = pd.DataFrame(rows, columns=["word", "count"])
    if df.empty:
        df = pd.DataFrame([{"word": "waiting", "count": 0}])

    return (
        alt.Chart(df)
        .mark_bar()
        .encode(
            x=alt.X("count:Q", title="Frecuencia"),
            y=alt.Y("word:N", sort="-x", title="Palabra"),
            tooltip=["word:N", "count:Q"],
        )
        .properties(height=600)
    )


bootstrap_state()
refresh_data()

st.title("Ranking en tiempo real de palabras en nombres de metodos y funciones")
st.caption("Fuente: repositorios populares de GitHub en Python y Java")

default_top_n = int(os.getenv("TOP_N_DEFAULT", "20"))
top_n = st.sidebar.slider("Top N", min_value=5, max_value=100, value=default_top_n, step=5)
auto_refresh = st.sidebar.slider(
    "Refresco automatico (segundos)",
    min_value=1,
    max_value=30,
    value=3,
    step=1,
)
st_autorefresh(interval=auto_refresh * 1000, key="live-refresh")

metrics_col1, metrics_col2, metrics_col3 = st.columns(3)
metrics_col1.metric("Repositorios procesados", st.session_state.repos_processed)
metrics_col2.metric("Palabras distintas", len(st.session_state.counter))
metrics_col3.metric("Total de ocurrencias", sum(st.session_state.counter.values()))

st.altair_chart(build_chart(st.session_state.counter, top_n), use_container_width=True)

table_df = pd.DataFrame(st.session_state.counter.most_common(top_n), columns=["Palabra", "Frecuencia"])
st.dataframe(table_df, use_container_width=True, hide_index=True)
