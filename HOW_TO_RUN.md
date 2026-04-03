# How To Run Dataset Analyzer

This guide is written for beginners.

It shows how to run the project in:

- VS Code
- Jupyter Notebook

## Before You Start

Make sure you have:

- Python installed
- this project folder on your computer
- your dataset file ready

Supported dataset files:

- CSV
- TSV
- JSON
- ZIP
- Excel (`.xlsx` or `.xls`)

## Step 1: Open The Project Folder

Your project folder should contain files like:

- `dataset_analyzer.py`
- `requirements.txt`
- `README.md`
- `HOW_TO_RUN.md`

## Step 2: Install The Required Packages

Open a terminal in the project folder and run:

```powershell
python -m pip install -r requirements.txt
```

If that does not work, try:

```powershell
py -m pip install -r requirements.txt
```

This installs the libraries used by the project.

## Run In VS Code

### 1. Open The Folder

- Open VS Code
- Click `File`
- Click `Open Folder`
- Select the project folder

### 2. Open The Terminal

- Click `Terminal`
- Click `New Terminal`

The terminal should open at the bottom of VS Code.

### 3. Run The Analyzer

Use one of these commands depending on your file type.

CSV example:

```powershell
python dataset_analyzer.py "C:\Users\YourName\Downloads\sample.csv"
```

Excel example:

```powershell
python dataset_analyzer.py "C:\Users\YourName\Downloads\sample.xlsx"
```

ZIP example:

```powershell
python dataset_analyzer.py "C:\Users\YourName\Downloads\sample.zip"
```

If `python` does not work, try:

```powershell
py dataset_analyzer.py "C:\Users\YourName\Downloads\sample.csv"
```

### 4. Find The Output Files

After the script finishes, open the `outputs` folder in VS Code.

Inside it, a new folder will be created using the dataset name.

Example:

- `outputs/matches`

Inside that folder you will see:

- `analysis_report.md`
- `analysis_summary.json`
- `column_summary.csv`
- `charts`

### 5. View The Visualizations

Open the `charts` folder and click any `.png` file.

Examples:

- `bar_chart.png`
- `pie_chart.png`
- `line_chart.png`
- `scatter_plot.png`
- `histogram.png`
- `box_plot.png`
- `correlation_heatmap.png`

### 6. Best File To Read First

Open:

- `analysis_report.md`

This is the easiest file to understand first.

## Run In Jupyter Notebook

You can also use the analyzer inside a notebook.

### 1. Open A Terminal In The Project Folder

Open Command Prompt, PowerShell, Anaconda Prompt, or the VS Code terminal.

### 2. Install Packages

Run:

```powershell
python -m pip install -r requirements.txt
```

### 3. Start Jupyter Notebook

Run:

```powershell
jupyter notebook
```

This should open Jupyter in your browser.

### 4. Create A New Python Notebook

Inside Jupyter:

- click `New`
- choose `Python 3`

### 5. Import And Run The Analyzer

In the first code cell, run:

```python
from dataset_analyzer import analyze_dataset

result = analyze_dataset(r"C:\Users\YourName\Downloads\sample.csv")
result
```

For Excel:

```python
from dataset_analyzer import analyze_dataset

result = analyze_dataset(r"C:\Users\YourName\Downloads\sample.xlsx")
result
```

### 6. See Where The Output Was Saved

In a new cell, run:

```python
print(result["output_dir"])
```

### 7. View The Created Chart Files

In a new cell, run:

```python
from pathlib import Path

charts_dir = Path(result["output_dir"]) / "charts"
list(charts_dir.glob("*.png"))
```

### 8. Display The Charts Inside The Notebook

In a new cell, run:

```python
from IPython.display import Image, display
from pathlib import Path

charts_dir = Path(result["output_dir"]) / "charts"

for image_file in charts_dir.glob("*.png"):
    print(image_file.name)
    display(Image(filename=str(image_file)))
```

## If The Notebook Is In A Different Folder

If your notebook is not saved inside this project folder, Python may not find `dataset_analyzer.py`.

In that case, run this first:

```python
import sys

sys.path.append(r"C:\path\to\project 1 bugendaitech")
from dataset_analyzer import analyze_dataset
```

## Common Problems And Fixes

### Problem: Dataset not found

This means the file path is wrong.

Fix:

- check the file name carefully
- check the file extension carefully
- copy the full file path again
- keep the full path inside quotes

### Problem: `openpyxl` error for Excel

Fix:

```powershell
python -m pip install openpyxl
```

### Problem: `python` command does not work

Fix:

Try:

```powershell
py dataset_analyzer.py "C:\Users\YourName\Downloads\sample.csv"
```

### Problem: Charts are missing

This may be normal for some datasets.

Reason:

- some datasets do not contain suitable numeric columns
- some datasets do not contain suitable categorical columns
- some datasets do not contain suitable date columns

The script skips charts that do not fit the dataset.

## Very Short Version

If you only want the shortest possible steps:

1. Open terminal in the project folder
2. Run `python -m pip install -r requirements.txt`
3. Run `python dataset_analyzer.py "C:\path\to\your\dataset.csv"`
4. Open the `outputs` folder
5. Open `analysis_report.md` and the `charts` folder
