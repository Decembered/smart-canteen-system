import streamlit as st


def kpi_row(metrics):
    cols = st.columns(len(metrics))
    for col, m in zip(cols, metrics):
        with col:
            st.metric(
                label=m.get("label", ""),
                value=m.get("value", "N/A"),
                delta=m.get("delta"),
                delta_color=m.get("delta_color", "normal"),
            )


def section_header(text, level=2):
    if level == 2:
        st.subheader(text)
    elif level == 3:
        st.markdown(f"### {text}")
    st.divider()
