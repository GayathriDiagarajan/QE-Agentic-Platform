# Launches the QE Agent Streamlit app using the venv that lives OUTSIDE OneDrive
# (a venv inside OneDrive gets corrupted by sync, hence the external location).
& "C:\Users\a823415\qe-agent-venv\Scripts\streamlit.exe" run "$PSScriptRoot\streamlit_app.py"
