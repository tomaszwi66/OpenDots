![OpenDots on a laptop with the turquoise Dot mascot. Free local AI for Python, web research, memory and voice.](OpenDots-banner.png)

# OpenDots

**A bilingual Windows companion for local AI.** Built by [Tomasz Wietrzykowski](https://github.com/tomaszwi66).

[Polska wersja](README.pl.md) · [Ollama](https://ollama.com/) · [Open WebUI](https://github.com/open-webui/open-webui)

Ask a local model for Python code, review it, run it in the browser and bring the results back into the same conversation. OpenDots connects those steps through one floating button in Open WebUI.

## Standard or Creative

Install.cmd asks for a chat model, then an edition. **Standard** installs the chat tools. **Creative** also downloads [ComfyUI 0.46.0](https://github.com/Comfy-Org/ComfyUI/releases/tag/v0.46.0), CUDA PyTorch and [FLUX.2 Klein 4B](https://huggingface.co/black-forest-labs/FLUX.2-klein-4B) with its encoder and VAE. Allow at least 30 GB extra on the Windows user drive. The three weights alone total about 16.1 GB. Use a compatible NVIDIA GPU and a CUDA 13 compatible driver.

After installation restart Windows if the previous service is running. Open Dot > **Images** as the local administrator. Wait for ComfyUI to start on 127.0.0.1:8191, enter a prompt, generate and click the result to download a 1024 x 1024 PNG. Finish chat generation first. This tool unloads the selected Ollama model before rendering and requests GPU cleanup afterwards. Images remain in the local ComfyUI output folder. Creative is experimental. The complete download and GPU pipeline still need a clean-machine test.

## Choose your model

| Install option | Best for | Download |
| --- | --- | --- |
| 1. Qwen 4 35B-A3B, Q4_K_M | Text, screenshots and image questions. OpenDots sets a 32K context. | About 37 GB for the model alone |
| 2. Qwen3 4B | Text chat on smaller machines | A few GB |

Choose one during setup. [Qwen 4](https://ollama.com/library/qwen4:35b-a3b-q4_K_M) needs substantial system and GPU memory. Start with option 2 if resources are limited. File size is not a VRAM requirement. Allow extra disk space for dependencies and data.

## Try it in a minute

After setup, click the turquoise Dot or press **Alt+D**. Open **Workspace**, pick **Chart and PDF** and run the example. Download the PNG and PDF. For your own data, attach a CSV in Workspace, select **CSV analysis** and inspect the summary before inserting it into chat.

| Tool | What it does |
| --- | --- |
| Workspace | Runs Python in a Pyodide worker. Includes chart, PDF, Word, Excel and CSV examples. |
| Web research | Sends up to three queries to web search. A local model compares excerpts or snippets and produces a Markdown report with source links. |
| Memory | Add, review, edit and delete Open WebUI memories. Suggestions stay in chat until you act on them. |
| GPU and voice | Inspect Ollama VRAM usage, request model unloading and read results with an installed local voice. |

## Windows setup

1. Install [Python 3.12 x64](https://www.python.org/downloads/windows/) with Tk and the Python launcher. Use Windows 11 with Edge and WinGet. If WinGet is unavailable, install [Ollama](https://ollama.com/download/windows) first.
2. Download this repository with **Code > Download ZIP** and extract it to a writable folder.
3. Review and run **Install.cmd**. It creates a virtual environment, installs the dependencies, uses or installs Ollama and downloads your selected model. Allow time and disk space for several GB of downloads.
4. Run **Start.cmd**. Create a local Open WebUI account if prompted. The first account administers this instance. First startup may download additional assets.
5. Choose **English** or **Polski** in the Dot panel. The initial setting follows the Windows display language. Open WebUI has a separate language setting. Install a matching local Windows voice for speech.

OpenDots uses [127.0.0.1:8787](http://127.0.0.1:8787) and Ollama on port 11434. Closing the window leaves the services available. Logs, settings and chat data live under `%LOCALAPPDATA%\OpenDotsCommunity`. Keep that directory private.

### Use another model

Run `ollama pull` with the desired model tag. Set the exact tag in the `model` field of `settings.json` in the data directory, restart the service and select the model in chat. For screenshots, choose a vision-capable model. For Qwen 4 use `opendots-qwen4:32k`. Rerunning Install.cmd changes your model selection and preserves other preferences.

## Privacy and limits

- Chat inference uses your local Ollama service. Setup and web research need internet access. Search providers receive your queries. Check original sources before relying on a generated report.
- Review code before running it. A browser worker is not a security boundary for hostile code. Workspace files are temporary. Download your results before reloading.
- This Community preview ships the integration code and artwork. It excludes private conversations, credentials, personal voice models, ComfyUI weights and the large offline recovery archive.
- The integration targets Open WebUI 0.14.3 and uses its internal frontend and API routes. Retest after changing versions. A clean Windows install has not yet been verified end to end.

## Project map

`opendots.py` starts the local server and centered Edge window. `dot.js` connects chat to the tools. `lab.html` and `lab.js` implement the bilingual panel. `worker.js` runs Python separately from the chat UI.

OpenDots is an independent project. Open WebUI, Ollama, Pyodide and downloaded models retain their respective licenses.

