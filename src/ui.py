import io
import os
import sys
import json
import tempfile
import pandas as pd
import streamlit as st

# Ensure project root is on sys.path so `src` package is importable when Streamlit runs the file
ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from src.parser import parse_text, parse_file


st.set_page_config(page_title='Statement Parser', layout='wide')

st.title('Credit Card Statement Parser')

st.markdown(
    'Upload one or more PDF / text statements or pick a sample from the project `samples/` folder. ' 
    'The app will parse each file and show parsed fields and normalized values.'
)

uploaded = st.file_uploader('Upload PDF or TXT files', type=['pdf', 'txt'], accept_multiple_files=True)

col1, col2 = st.columns([1, 3])
with col1:
    st.header('Samples')
    samples = []
    sample_dir = os.path.join(os.path.dirname(__file__), '..', 'samples')
    sample_dir = os.path.normpath(sample_dir)
    if os.path.isdir(sample_dir):
        for fn in os.listdir(sample_dir):
            if fn.lower().endswith(('.txt', '.pdf')):
                samples.append(os.path.join(sample_dir, fn))
    sel = st.selectbox('Choose a sample (or keep default)', ['-- none --'] + [os.path.basename(s) for s in samples])
    if st.button('Load sample into uploader') and sel != '-- none --':
        # read sample file and put into a pseudo uploaded list by writing to temp file
        fp = os.path.join(os.path.dirname(__file__), '..', 'samples', sel)
        st.session_state['loaded_sample'] = fp

with col2:
    st.header('Parsed output')
    results = []

    # collect files to process: uploaded files take precedence, then session loaded sample
    files_to_process = []
    if uploaded:
        files_to_process = uploaded
    elif st.session_state.get('loaded_sample'):
        files_to_process = [st.session_state['loaded_sample']]

    if files_to_process:
        for f in files_to_process:
            # f can be Streamlit UploadedFile or a path string
            try:
                if hasattr(f, 'read'):
                    # an UploadedFile
                    name = f.name
                    data = f.read()
                    if name.lower().endswith('.pdf'):
                        # save to temp file and parse
                        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp:
                            tmp.write(data)
                            tmp.flush()
                            parsed = parse_file(tmp.name)
                        os.unlink(tmp.name)
                    else:
                        text = data.decode('utf-8', errors='ignore')
                        parsed = parse_text(text)
                else:
                    # path string (sample)
                    parsed = parse_file(f)
                    name = os.path.basename(f)
                parsed['__file'] = name
            except Exception as e:
                parsed = {'issuer': 'error', 'parse_error': str(e), '__file': getattr(f, 'name', str(f))}
            results.append(parsed)

        # show first result prominently
        first = results[0]
        st.subheader(f"First file: {first.get('__file')}")
        st.json(first)

        # table view for all results
        df = pd.DataFrame(results)
        st.subheader('All parsed results (table)')
        st.dataframe(df)

        # download buttons
        st.download_button('Download JSONL', data='\n'.join(json.dumps(r) for r in results), file_name='results.jsonl', mime='application/json')
        csv_buf = io.StringIO()
        df.to_csv(csv_buf, index=False)
        st.download_button('Download CSV', data=csv_buf.getvalue(), file_name='results.csv', mime='text/csv')
    else:
        st.info('No files selected. Upload PDFs or TXT files, or pick a sample from the left.')

st.markdown('---')
st.markdown('Tips: use the `--dir` batch CLI for large folders; this UI is intended for quick interactive exploration and demos.')
