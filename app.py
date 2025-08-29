import streamlit as st
import pandas as pd
from datetime import datetime
import io

# --- Page setup ---
st.set_page_config(page_title="Nighantuvu – Living Dictionary", layout="wide")
st.markdown("<h1 style='text-align:center;color:#2E4057;'>Nighantuvu – Living Dictionary</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center;color:#6c757d;'>Add words, idioms, and meanings from Indian languages.</p>", unsafe_allow_html=True)
st.write("---")

# --- Store entries in session ---
if 'entries' not in st.session_state:
    st.session_state['entries'] = []

# --- Sidebar stats ---
with st.sidebar:
    st.header("Stats")
    st.write(f"Total entries: {len(st.session_state['entries'])}")
    langs = set([entry['language'] for entry in st.session_state['entries']])
    st.write(f"Languages: {len(langs)}")
    st.markdown("---")
    st.markdown("Contribute your words to help preserve Indian languages.")

# --- Add new word ---
st.subheader("Add a Word or Idiom")
with st.form("add_form", clear_on_submit=True):
    word_input = st.text_input("Word / Idiom")
    
    language_options = ["Hindi","Telugu","Tamil","Bengali","Marathi","Gujarati",
                        "Kannada","Malayalam","Punjabi","Odia","Assamese",
                        "Sanskrit","Urdu","Other"]
    language_input = st.selectbox("Language", language_options)
    if language_input == "Other":
        language_input = st.text_input("Specify Language", "")

    meaning_input = st.text_area("Meaning")
    usage_input = st.text_area("Usage (optional)")
    contributor_input = st.text_input("Your Name (optional)")

    if st.form_submit_button("Add"):
        if not word_input.strip() or not meaning_input.strip():
            st.warning("Word and Meaning are required.")
        else:
            st.session_state['entries'].append({
                "word": word_input.strip(),
                "language": language_input.strip() if language_input else "Unknown",
                "meaning": meaning_input.strip(),
                "usage": usage_input.strip() if usage_input else "",
                "contributor": contributor_input.strip() if contributor_input else "Anonymous",
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
            st.success(f"'{word_input}' added!")

st.write("---")

# --- Browse & Search ---
st.subheader("Browse Dictionary")
if st.session_state['entries']:
    df = pd.DataFrame(st.session_state['entries'])
    col1, col2 = st.columns([2,1])
    with col1:
        search_term = st.text_input("Search")
    with col2:
        filter_language = st.selectbox("Filter by Language", ["All"] + sorted(df["language"].unique()))

    filtered_entries = df.copy()
    if search_term.strip():
        filtered_entries = filtered_entries[
            filtered_entries.apply(lambda row: search_term.lower() in row['word'].lower() 
                                   or search_term.lower() in row['meaning'].lower() 
                                   or search_term.lower() in row['usage'].lower(), axis=1)
        ]
    if filter_language != "All":
        filtered_entries = filtered_entries[filtered_entries['language'] == filter_language]

    for idx, row in filtered_entries[::-1].iterrows():
        st.markdown(f"""
        <div style="background:#f8f9fa;padding:8px;margin-bottom:8px;border-left:3px solid #FF6B35;border-radius:6px;">
            <strong>{row['word']}</strong> <span style="color:#FF6B35;">{row['language']}</span><br>
            <em>Meaning:</em> {row['meaning']}<br>
            {f"<em>Usage:</em> {row['usage']}" if row['usage'] else ""}
            <div style="font-size:0.8rem;color:#555;margin-top:3px;">By {row['contributor']} | {row['timestamp']}</div>
        </div>
        """, unsafe_allow_html=True)

    csv_data = filtered_entries.to_csv(index=False).encode('utf-8')
    st.download_button("Download CSV", csv_data, file_name=f"nighantuvu_{datetime.now().strftime('%Y%m%d')}.csv", mime="text/csv")
else:
    st.info("No entries yet. Start adding some!")

st.write("---")
st.markdown("<p style='text-align:center;color:gray;font-size:12px;'>Nighantuvu – Living Dictionary | Open-source</p>", unsafe_allow_html=True)
