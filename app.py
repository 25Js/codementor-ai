"""Main Streamlit application for CodeMentor AI."""

import streamlit as st

def main():
    st.set_page_config(page_title="CodeMentor AI", layout="wide")
    st.title("CodeMentor AI - DSA Learning Assistant")
    
    st.write("Welcome to CodeMentor AI!")

if __name__ == "__main__":
    main()
