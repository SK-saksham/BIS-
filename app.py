import streamlit as st
import os
import json
import time
try:
    from src.pipeline import RAGPipeline
except ImportError as e:
    st.error("System is initializing. Please refresh in a moment.")
    st.stop()

# Page Config
st.set_page_config(page_title="BIS Standards Intelligence", layout="centered", page_icon="🏗️")

# Advanced Custom CSS
st.markdown("""
<style>
    #MainMenu {visibility: hidden;}
    header {visibility: hidden !important;}
    footer {visibility: hidden !important;}
    .main { background-color: #0e1117; padding-top: 1rem !important; }
    .stTextInput>div>div>input {
        border-radius: 12px;
        border: 2px solid #3498db;
        padding: 18px;
        background-color: #1e2129 !important;
        color: #fafafa !important;
    }
    .recommendation-card {
        background-color: #1e2129;
        padding: 20px;
        border-radius: 12px;
        border-left: 6px solid #3498db;
        margin-bottom: 20px;
    }
    .standard-id { color: #3498db; font-size: 1.3rem; font-weight: 800; }
    .rationale-text { color: #dddddd; font-size: 0.95rem; line-height: 1.6; }
</style>
""", unsafe_allow_html=True)

@st.cache_resource(show_spinner=False)
def get_pipeline():
    pipeline = RAGPipeline(pdf_path="dataset.pdf")
    pipeline.initialize(max_pages=100) 
    return pipeline

pipeline = get_pipeline()

st.title("🏗️ BIS Standards Intelligence")
st.markdown("<p style='color: #aaa;'>Instant Retrieval Mode | Hardware-Agnostic Engine</p>", unsafe_allow_html=True)

query = st.text_input("", placeholder="Enter your material or technical requirement...", label_visibility="collapsed")

if query:
    try:
        # Simplified execution flow to prevent hangs
        with st.spinner("Processing request..."):
            # 1. Processing
            processed = pipeline.processor.process_query(query)
            corrected_query = processed.get("original_query", query)
            
            # 2. Retrieval
            query_emb = pipeline.embedder.generate_embeddings([processed["expanded_query"]])
            top_chunks = pipeline.hybrid_retriever.retrieve(processed["expanded_query"], query_emb, top_k=8)
            
            # 3. Synthesis
            raw_result = pipeline.generator.generate_response("ui_query", corrected_query, top_chunks)
            result = pipeline.validator.validate_response(raw_result, top_chunks)
            
        # Display Results
        recs = result.get("recommendations", [])
        if not recs:
            st.warning("No specific standards found. Try a more technical description.")
        else:
            st.markdown(f"### 📋 Results for: {corrected_query}")
            for rec in recs:
                st.markdown(f"""
                <div class="recommendation-card">
                    <div class="standard-id">{rec['standard_id']}</div>
                    <div class="rationale-text">
                        {rec['detailed_rationale']}
                    </div>
                </div>
                """, unsafe_allow_html=True)

    except Exception as e:
        st.error("Operation failed. Please try a different query.")

st.divider()
st.caption("BIS Engine | High-Speed Response Mode")
