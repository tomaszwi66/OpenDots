@echo off
setlocal
cd /d "%~dp0"
echo OpenDots - Windows x64 - Python 3.12
echo Downloads Open WebUI, Ollama if missing, and a model. Internet required.
echo Pobieranie Open WebUI, Ollamy i modelu. Wymagany internet.
echo [1] Qwen 4 35B-A3B - text + images, 32K context, 37 GB download
echo [2] Qwen3 4B - text only, lighter / mniejsze wymagania
choice /c 12 /n /m "Choose model / Wybierz model [1/2]: "
if errorlevel 3 goto error
if errorlevel 2 (
 set "DOT_MODEL=qwen3:4b"
) else (
 set "DOT_MODEL=opendots-qwen4:32k"
)
echo [1] Standard - chat / czat
echo [2] Creative - chat + ComfyUI + FLUX.2 Klein 4B, NVIDIA CUDA 13, 30 GB+ extra
choice /c 12 /n /m "Choose edition / Wybierz wersje [1/2]: "
if errorlevel 3 goto error
if errorlevel 2 (set "DOT_CREATIVE=1") else (set "DOT_CREATIVE=0")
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
if "%DOT_MODEL%"=="opendots-qwen4:32k" (
 ollama pull qwen4:35b-a3b-q4_K_M || goto error
 ollama create opendots-qwen4:32k -f Modelfile || goto error
) else (
 ollama pull qwen3:4b || goto error
)
if "%DOT_CREATIVE%"=="1" (
 .venv\Scripts\python.exe creative.py || goto error
)
.venv\Scripts\python.exe opendots.py --setup || goto error
powershell.exe -NoProfile -Command "$f=Join-Path ([Environment]::GetFolderPath('Desktop')) 'OpenDots Community.lnk'; if(!(Test-Path -LiteralPath $f)){$s=(New-Object -ComObject WScript.Shell).CreateShortcut($f);$s.TargetPath=Join-Path $pwd '.venv\Scripts\pythonw.exe';$s.Arguments='opendots.py';$s.IconLocation=Join-Path $pwd 'Dot.ico';$s.WorkingDirectory=$pwd.Path;$s.Save()}"
echo Ready - open Start.cmd / Gotowe - otworz Start.cmd
pause
exit /b 0
:error
echo Check Python 3.12, Ollama and internet / Sprawdz Python 3.12, Ollama i internet
pause
exit /b 1
