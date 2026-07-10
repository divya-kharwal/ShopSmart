import streamlit as st


def render_dashboard_shell(title: str = 'ShopSmart Dashboard'):
    st.set_page_config(page_title=title, page_icon='🛍️', layout='wide')
    st.title(title)
    st.caption('AI-powered e-commerce analytics for business growth')
