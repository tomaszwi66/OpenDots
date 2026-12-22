@echo off
setlocal
cd /d "%~dp0"
echo OpenDots - Windows x64 - Python 3.12
echo Downloads Open WebUI, Ollama if missing, and a model. Internet required.
echo Pobieranie Open WebUI, Ollamy i modelu. Wymagany internet.
if not defined DOT_MODEL set "DOT_MODEL=qwen3:4b"
set "PATH=%LOCALAPPDATA%\Programs\Ollama;%PATH%"
set "PY=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if not exist "%PY%" (
 py -3.12 -m venv .venv || goto error
) else (
 "%PY%" -m venv .venv || goto error
)
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto error
where ollama >nul 2>nul || winget install --id Ollama.Ollama -e
set "OLLAMA_HOST=127.0.0.1:11434"
ollama list >nul 2>nul || start "OpenDots - Ollama" /min ollama serve
timeout /t 5 >nul
ollama pull "%DOT_MODEL%" || goto error
.venv\Scripts\python.exe opendots.py --setup || goto error
powershell.exe -NoProfile -Command "$f=Join-Path ([Environment]::GetFolderPath('Desktop')) 'OpenDots Community.lnk'; if(!(Test-Path -LiteralPath $f)){$s=(New-Object -ComObject WScript.Shell).CreateShortcut($f);$s.TargetPath=Join-Path $pwd '.venv\Scripts\pythonw.exe';$s.Arguments='opendots.py';$s.IconLocation=Join-Path $pwd 'Dot.ico';$s.WorkingDirectory=$pwd.Path;$s.Save()}"
echo Ready - open Start.cmd / Gotowe - otworz Start.cmd
pause
exit /b 0
:error
echo Check Python 3.12, Ollama and internet / Sprawdz Python 3.12, Ollama i internet
pause
exit /b 1
