@echo off
REM Run Streamlit UI using the project's python interpreter
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run src/ui.py
