# Dataset Analyzer

This project contains a reusable Python script that can analyze many different datasets and save the results in a clean output folder.

## What This Project Does

The analyzer can:

- count rows and columns
- list column names
- detect data types
- show non-null, missing, and unique values
- calculate mean, median, minimum, and maximum for numeric columns where applicable
- detect simple patterns in numeric, categorical, and date columns
- create visualizations such as bar chart, pie chart, line chart, scatter plot, histogram, box plot, and correlation heatmap when the dataset supports them

## Supported Dataset Types

The script supports:

- `.csv`
- `.tsv`
- `.json`
- `.zip` containing a supported dataset
- `.xlsx`
- `.xls`

## Project Files

- `dataset_analyzer.py`: main reusable script
- `requirements.txt`: packages needed to run the project
- `README.md`: overview of the project
- `HOW_TO_RUN.md`: beginner-friendly step-by-step run guide for VS Code and Jupyter Notebook
- `outputs/`: reports and charts created after each run

## Required Python Packages

Install the packages with:

```powershell
python -m pip install -r requirements.txt
```

If your system uses `py`, you can also run:

```powershell
py -m pip install -r requirements.txt
```

## Quick Start

Run a CSV file:

```powershell
python dataset_analyzer.py "C:\path\to\your\dataset.csv"
```

Run an Excel file:

```powershell
python dataset_analyzer.py "C:\path\to\your\dataset.xlsx"
```

Run a ZIP file:

```powershell
python dataset_analyzer.py "C:\path\to\your\archive.zip"
```

Choose a custom output folder:

```powershell
python dataset_analyzer.py "C:\path\to\your\dataset.csv" --output-dir "C:\path\to\results"
```

## What Gets Created After Each Run

Inside the output folder for that dataset, the script creates:

- `analysis_report.md`: readable summary report
- `analysis_summary.json`: full machine-readable result
- `column_summary.csv`: table of column details
- `charts/`: saved PNG charts

## Included Sample Outputs

This repository already includes two final sample output folders for reference:

- `outputs/AB_NYC_2019_chart_update_v2b`: final Airbnb NYC sample output
- `outputs/matches`: final matches dataset output

These folders show the kind of reports, summaries, and charts the analyzer creates.

## Reusable Python Function

You can also use the script inside Python code or inside a notebook:

```python
from dataset_analyzer import analyze_dataset

result = analyze_dataset(r"C:\path\to\dataset.csv")
print(result["output_dir"])
```

## Best File To Read Next

If you are new, open this file next:

- `HOW_TO_RUN.md`

That file explains the project step by step for:

- VS Code
- Jupyter Notebook

## Important Notes

- If your file path has spaces, keep it inside quotes.
- Excel support uses `openpyxl`.
- Some visualizations may be skipped if the dataset does not have suitable columns.
- The script is reusable and is not hardcoded to only one sample dataset.
