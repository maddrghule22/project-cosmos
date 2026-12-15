$env:PATH = "C:\Users\darsh\AppData\Local\Programs\Python\Python312\;$env:PATH"
$env:PYTHONPATH = "C:\Users\darsh\OneDrive\Desktop\project cosmos\src"
$proxy = $null
Start-Process -FilePath "streamlit" -ArgumentList "run", "app/streamlit_app.py", "--server.port", "8501", "--server.headless", "true" -WorkingDirectory "C:\Users\darsh\OneDrive\Desktop\project cosmos"
Write-Host "Streamlit app starting on http://localhost:8501"