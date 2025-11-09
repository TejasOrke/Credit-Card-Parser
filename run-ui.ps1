# PowerShell helper to run the Streamlit UI
Write-Output "Ensuring pip and dependencies are installed..."
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Write-Output "Starting Streamlit..."
python -m streamlit run src/ui.py
