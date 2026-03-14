$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$venv311Python = Join-Path $projectRoot ".venv311\Scripts\python.exe"
$venvPython = Join-Path $projectRoot ".venv\Scripts\python.exe"

# Free default Streamlit port if another stale process is still listening.
$conn = Get-NetTCPConnection -LocalPort 8501 -State Listen -ErrorAction SilentlyContinue
if ($conn) {
    $procIds = $conn | Select-Object -ExpandProperty OwningProcess -Unique
    foreach ($procId in $procIds) {
        Stop-Process -Id $procId -Force -ErrorAction SilentlyContinue
    }
    Start-Sleep -Milliseconds 400
}

if (Test-Path $venv311Python) {
    & $venv311Python -m streamlit run "$projectRoot\streamlit_app.py" --server.headless false --server.port 8501
} elseif (Test-Path $venvPython) {
    & $venvPython -m streamlit run "$projectRoot\streamlit_app.py" --server.headless false --server.port 8501
} else {
    Write-Warning ".venv not found. Falling back to system python."
    python -m streamlit run "$projectRoot\streamlit_app.py" --server.headless false --server.port 8501
}
