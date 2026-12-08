# RADA Project Decision Agent — Streamlit prototype

A local Streamlit version of the RADA decision prototype. It recommends an A3 Chart or a 4 Corner Chart, guides completion of the four-corner chart, provides automated corner-specific suggestions, and exports the chart to a Word document.

## Prerequisites

- Python 3.10–3.12 and pip. On Windows, check **Add Python to PATH** when installing Python.
- Internet access for the initial dependency installation. Once dependencies are installed, the app and its checks run locally without an internet connection or API key.

## Windows (PowerShell)

Unzip the download, open PowerShell in the extracted `RADA_Streamlit_App` folder, and run:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

You can also double-click `run_windows.bat`. On first use it creates the virtual environment and installs the dependencies. Leave the terminal window open while using the app.

## macOS / Linux

Open Terminal in the extracted `RADA_Streamlit_App` folder and run:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

Alternatively run `bash run_mac_linux.sh`. On first use it creates the virtual environment and installs the dependencies. Leave the terminal open while using the app.

Streamlit normally opens a browser automatically. If it does not, open the **Local URL** shown in the terminal (typically http://localhost:8501). Stop the server with Ctrl+C.

## Using the prototype

1. Enter a project description and click **Review project**. Confirm department quantity and duration, then click **Get decision**.
2. An A3 decision ends with a short explanation. A 4 Corner Chart decision opens the chart editor.
3. Fill in the four corners and the Plan table. Six Plan rows are provided; add rows using the table's controls. Use the information icons for help.
4. Click **Submit for quality check** for a score and suggestions identified by corner. Edit and check again as needed.
5. Click **Export to Word (.docx)**. The downloaded document contains only the chart. Review it and move it to the appropriate folder.

## Decision and quality limitations

The prototype maps longer multi-department projects to A3. Exactly four weeks is a provisional A3 because the supplied decision chart does not specify that boundary. For short multi-department work, wording such as “clear and limited scope” in the prompt selects a 4 Corner Chart; an unspecified scope produces a provisional A3.

The review uses offline rules and simple language patterns, not a trained NLP model. It checks for missing fields, vague wording, numeric goal targets, timeframes, and inconsistent plan dates. The score is a completeness aid, not a validated measure of correctness, necessity, appropriateness, feasibility, or full SMART compliance. Human review remains necessary.

The app processes inputs locally and does not automatically save project content between sessions. Do not enter patient-identifying information. The downloadable document is saved to your browser's downloads location; it is not automatically uploaded to a shared drive.

## Troubleshooting

- If `py` is unavailable, install Python or try `python` in its place. On macOS/Linux, install Python and the `venv` module if necessary.
- If port 8501 is busy, run `python -m streamlit run app.py --server.port 8502` using the virtual environment's Python.
- If packages cannot be installed, connect to the internet for setup and retry the `pip install` command.
