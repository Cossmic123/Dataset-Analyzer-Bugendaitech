from __future__ import annotations

import argparse
import json
import os
import re
import tempfile
import warnings
import zipfile
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent
MPLCONFIGDIR = Path(tempfile.gettempdir()) / "dataset_analyzer_mpl" / f"session_{os.getpid()}"
MPLCONFIGDIR.mkdir(parents=True, exist_ok=True)
os.environ["MPLCONFIGDIR"] = str(MPLCONFIGDIR)

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

sns.set_theme(style="whitegrid")

DATE_NAME_HINTS = ("date", "time", "day", "month", "year")
NUMERIC_PRIORITY_HINTS = (
    "price",
    "amount",
    "cost",
    "sales",
    "revenue",
    "count",
    "score",
    "rating",
    "review",
    "age",
    "size",
    "quantity",
    "total",
    "number",
)
SUMMARY_METRIC_HINTS = (
    "price",
    "amount",
    "cost",
    "sales",
    "revenue",
    "score",
    "rating",
    "age",
    "size",
    "quantity",
    "total",
    "review",
    "count",
    "minimum",
    "maximum",
    "availability",
)
DATE_VALUE_PATTERN = re.compile(
    r"(?:\d{1,4}[-/]\d{1,2}[-/]\d{1,4})|(?:\d{1,2}:\d{2})|(?:[A-Za-z]{3,9}\s+\d{1,2},?\s+\d{2,4})"
)


def safe_value(value: Any) -> Any:
    if pd.isna(value):
        return None
    if isinstance(value, pd.Timestamp):
        return value.isoformat()
    if hasattr(value, "item"):
        value = value.item()
    if isinstance(value, float):
        return round(value, 4)
    return value


def load_json(path: Path) -> pd.DataFrame:
    try:
        return pd.read_json(path)
    except ValueError:
        return pd.read_json(path, lines=True)


def load_from_zip(path: Path) -> tuple[pd.DataFrame, str]:
    supported_suffixes = {".csv", ".tsv", ".json", ".xlsx", ".xls"}
    with zipfile.ZipFile(path) as archive:
        members = sorted(
            name
            for name in archive.namelist()
            if Path(name).suffix.lower() in supported_suffixes
        )
        if not members:
            raise ValueError(
                "ZIP file does not contain a supported dataset. "
                "Use CSV, TSV, JSON, XLSX, or XLS."
            )

        target = members[0]
        suffix = Path(target).suffix.lower()
        with archive.open(target) as raw_file:
            if suffix == ".csv":
                dataframe = pd.read_csv(raw_file, low_memory=False)
            elif suffix == ".tsv":
                dataframe = pd.read_csv(raw_file, sep="\t", low_memory=False)
            elif suffix == ".json":
                try:
                    dataframe = pd.read_json(raw_file)
                except ValueError:
                    raw_file.seek(0)
                    dataframe = pd.read_json(raw_file, lines=True)
            elif suffix in {".xlsx", ".xls"}:
                try:
                    dataframe = pd.read_excel(raw_file)
                except ImportError as exc:
                    raise RuntimeError(
                        "Excel files inside ZIP archives need the 'openpyxl' package. "
                        "Please install it or convert the file to CSV."
                    ) from exc
            else:
                raise ValueError(f"Unsupported file inside ZIP: {target}")

    return dataframe, target


def load_dataset(dataset_path: str | Path) -> tuple[pd.DataFrame, dict[str, Any]]:
    path = Path(dataset_path)
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")

    suffix = path.suffix.lower()
    metadata: dict[str, Any] = {
        "source_path": str(path.resolve()),
        "source_name": path.name,
        "source_type": suffix or "unknown",
    }

    if suffix == ".csv":
        dataframe = pd.read_csv(path, low_memory=False)
    elif suffix == ".tsv":
        dataframe = pd.read_csv(path, sep="\t", low_memory=False)
    elif suffix == ".json":
        dataframe = load_json(path)
    elif suffix in {".xlsx", ".xls"}:
        try:
            dataframe = pd.read_excel(path)
        except ImportError as exc:
            raise RuntimeError(
                "Excel files need the 'openpyxl' package in this environment. "
                "Please install it or convert the file to CSV."
            ) from exc
    elif suffix == ".zip":
        dataframe, inner_name = load_from_zip(path)
        metadata["zip_member"] = inner_name
    else:
        raise ValueError(
            "Unsupported dataset format. Supported formats: CSV, TSV, JSON, XLSX, XLS, ZIP."
        )

    return dataframe, metadata


def convert_datetime_columns(dataframe: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    converted = dataframe.copy()
    converted_columns: list[str] = []

    for column in converted.columns:
        series = converted[column]
        if pd.api.types.is_datetime64_any_dtype(series):
            continue

        if not (
            pd.api.types.is_object_dtype(series) or pd.api.types.is_string_dtype(series)
        ):
            continue

        non_null = series.dropna()
        if non_null.empty:
            continue

        sample_size = min(len(non_null), 500)
        sample = non_null.astype(str).sample(sample_size, random_state=42)
        relaxed_threshold = any(hint in column.lower() for hint in DATE_NAME_HINTS)
        if not relaxed_threshold and not sample_looks_like_datetime(sample):
            continue

        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            parsed_sample = pd.to_datetime(sample, errors="coerce", cache=True)
        success_ratio = parsed_sample.notna().mean()
        threshold = 0.7 if relaxed_threshold else 0.9

        if success_ratio >= threshold:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", UserWarning)
                parsed_full = pd.to_datetime(series, errors="coerce", cache=True)
            if parsed_full.notna().sum() >= max(2, int(non_null.shape[0] * 0.6)):
                converted[column] = parsed_full
                converted_columns.append(column)

    return converted, converted_columns


def classify_column(series: pd.Series) -> str:
    if pd.api.types.is_datetime64_any_dtype(series):
        return "datetime"
    if pd.api.types.is_bool_dtype(series):
        return "boolean"
    if pd.api.types.is_numeric_dtype(series):
        return "numeric"

    non_null_count = int(series.notna().sum())
    unique_count = int(series.nunique(dropna=True))
    if non_null_count == 0:
        return "empty"

    unique_ratio = unique_count / non_null_count
    if unique_count <= 30 or unique_ratio <= 0.05:
        return "categorical"
    return "text"


def summarize_top_values(series: pd.Series, limit: int = 5) -> list[dict[str, Any]]:
    counts = (
        series.astype("string")
        .fillna("Missing")
        .value_counts(dropna=False)
        .head(limit)
    )
    return [
        {"value": str(index), "count": int(count)}
        for index, count in counts.items()
    ]


def sample_looks_like_datetime(sample: pd.Series) -> bool:
    text_sample = sample.astype(str).str.strip()
    if text_sample.empty:
        return False
    match_ratio = text_sample.str.contains(DATE_VALUE_PATTERN, regex=True, na=False).mean()
    return bool(match_ratio >= 0.6)


def build_column_summary(dataframe: pd.DataFrame) -> list[dict[str, Any]]:
    summary: list[dict[str, Any]] = []
    for column in dataframe.columns:
        series = dataframe[column]
        role = classify_column(series)
        entry: dict[str, Any] = {
            "column_name": column,
            "data_type": str(series.dtype),
            "inferred_role": role,
            "non_null_values": int(series.notna().sum()),
            "missing_values": int(series.isna().sum()),
            "unique_values": int(series.nunique(dropna=True)),
            "mean": None,
            "median": None,
            "min": None,
            "max": None,
            "top_values": None,
        }

        if pd.api.types.is_numeric_dtype(series):
            numeric_series = series.dropna()
            if not numeric_series.empty:
                entry["mean"] = safe_value(numeric_series.mean())
                entry["median"] = safe_value(numeric_series.median())
                entry["min"] = safe_value(numeric_series.min())
                entry["max"] = safe_value(numeric_series.max())
        elif pd.api.types.is_datetime64_any_dtype(series):
            datetime_series = series.dropna()
            if not datetime_series.empty:
                entry["min"] = safe_value(datetime_series.min())
                entry["max"] = safe_value(datetime_series.max())
        else:
            entry["top_values"] = summarize_top_values(series)

        summary.append(entry)

    return summary


def build_numeric_patterns(dataframe: pd.DataFrame) -> list[dict[str, Any]]:
    patterns: list[dict[str, Any]] = []
    numeric_frame = dataframe.select_dtypes(include="number")
    for column in numeric_frame.columns:
        series = numeric_frame[column].dropna()
        if series.empty:
            continue

        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1
        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr
        outlier_count = (
            int(((series < lower_bound) | (series > upper_bound)).sum()) if iqr > 0 else 0
        )

        patterns.append(
            {
                "column_name": column,
                "mean": safe_value(series.mean()),
                "median": safe_value(series.median()),
                "std_dev": safe_value(series.std()),
                "min": safe_value(series.min()),
                "max": safe_value(series.max()),
                "zero_values": int((series == 0).sum()),
                "outlier_count_iqr": outlier_count,
            }
        )

    return patterns


def build_categorical_patterns(dataframe: pd.DataFrame) -> list[dict[str, Any]]:
    patterns: list[dict[str, Any]] = []
    for column in dataframe.columns:
        series = dataframe[column]
        if classify_column(series) not in {"categorical", "text"}:
            continue

        unique_count = int(series.nunique(dropna=True))
        patterns.append(
            {
                "column_name": column,
                "unique_values": unique_count,
                "top_values": summarize_top_values(series),
            }
        )

    patterns.sort(key=lambda item: item["unique_values"])
    return patterns[:10]


def build_datetime_patterns(dataframe: pd.DataFrame) -> list[dict[str, Any]]:
    patterns: list[dict[str, Any]] = []
    for column in dataframe.columns:
        series = dataframe[column]
        if not pd.api.types.is_datetime64_any_dtype(series):
            continue

        non_null = series.dropna()
        if non_null.empty:
            continue

        patterns.append(
            {
                "column_name": column,
                "start": safe_value(non_null.min()),
                "end": safe_value(non_null.max()),
                "non_null_values": int(non_null.shape[0]),
                "unique_dates": int(non_null.nunique()),
            }
        )

    return patterns


def ranked_numeric_columns(dataframe: pd.DataFrame) -> list[str]:
    candidates: list[tuple[float, str]] = []
    for column in dataframe.select_dtypes(include="number").columns:
        series = dataframe[column].dropna()
        if series.empty or series.nunique() < 2:
            continue

        name = column.lower()
        score = float(min(series.nunique(), 100))
        score += float(series.notna().mean() * 20)

        if any(hint in name for hint in NUMERIC_PRIORITY_HINTS):
            score += 120.0
        if re.search(r"(^id$|_id$|^id_|identifier)", name):
            score -= 150.0
        if any(hint in name for hint in ("lat", "lon", "latitude", "longitude")):
            score -= 25.0

        candidates.append((score, column))

    candidates.sort(reverse=True)
    return [column for _, column in candidates]


def ranked_categorical_columns(dataframe: pd.DataFrame) -> list[str]:
    candidates: list[tuple[float, str]] = []
    for column in dataframe.columns:
        series = dataframe[column]
        role = classify_column(series)
        if role not in {"categorical", "text"}:
            continue

        unique_count = int(series.nunique(dropna=True))
        if unique_count < 2:
            continue

        score = 0.0
        if unique_count <= 8:
            score += 80.0
        elif unique_count <= 20:
            score += 60.0
        elif unique_count <= 50:
            score += 40.0
        else:
            score += 10.0

        score += float(series.notna().mean() * 20)
        if any(
            hint in column.lower()
            for hint in ("type", "group", "category", "class", "status", "region")
        ):
            score += 50.0
        if role == "text":
            score -= 15.0

        candidates.append((score, column))

    candidates.sort(reverse=True)
    return [column for _, column in candidates]


def ranked_summary_metric_columns(dataframe: pd.DataFrame) -> list[str]:
    candidates: list[tuple[float, str]] = []
    for column in dataframe.select_dtypes(include="number").columns:
        series = dataframe[column].dropna()
        if series.empty or series.nunique() < 2:
            continue

        name = column.lower()
        score = float(series.notna().mean() * 25)
        score += float(min(series.nunique(), 100))

        for index, hint in enumerate(SUMMARY_METRIC_HINTS):
            if hint in name:
                score += float(220 - (index * 8))

        if re.search(r"(^id$|_id$|^id_|identifier)", name):
            score -= 180.0
        if any(hint in name for hint in ("lat", "lon", "latitude", "longitude")):
            score -= 40.0

        candidates.append((score, column))

    candidates.sort(reverse=True)
    return [column for _, column in candidates]


def build_correlation_summary(dataframe: pd.DataFrame, limit: int = 8) -> list[dict[str, Any]]:
    numeric_candidates = ranked_numeric_columns(dataframe)
    selected_columns = numeric_candidates[:limit]
    if len(selected_columns) < 2:
        return []

    correlation_matrix = dataframe[selected_columns].corr(numeric_only=True)
    pairs: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()

    for column_a in correlation_matrix.columns:
        for column_b in correlation_matrix.columns:
            if column_a == column_b:
                continue
            pair_key = tuple(sorted((column_a, column_b)))
            if pair_key in seen:
                continue
            seen.add(pair_key)
            pairs.append(
                {
                    "column_a": column_a,
                    "column_b": column_b,
                    "correlation": safe_value(correlation_matrix.loc[column_a, column_b]),
                }
            )

    pairs.sort(key=lambda item: abs(item["correlation"]), reverse=True)
    return pairs[:10]


def pick_column_with_preferences(
    candidates: list[str],
    used_columns: set[str] | None = None,
) -> str | None:
    if not candidates:
        return None

    used_columns = used_columns or set()
    for column in candidates:
        if column not in used_columns:
            return column
    return candidates[0]


def pick_pie_column(
    dataframe: pd.DataFrame,
    used_categorical: set[str] | None = None,
) -> str | None:
    candidates = [
        column
        for column in ranked_categorical_columns(dataframe)
        if 2 <= int(dataframe[column].nunique(dropna=True)) <= 8
    ]
    return pick_column_with_preferences(candidates, used_categorical)


def pick_bar_column(
    dataframe: pd.DataFrame,
    used_categorical: set[str] | None = None,
) -> str | None:
    focused_candidates = [
        column
        for column in ranked_categorical_columns(dataframe)
        if 2 <= int(dataframe[column].nunique(dropna=True)) <= 15
    ]
    if focused_candidates:
        return pick_column_with_preferences(focused_candidates, used_categorical)
    return pick_column_with_preferences(ranked_categorical_columns(dataframe), used_categorical)


def pick_line_column(
    dataframe: pd.DataFrame,
    used_datetime: set[str] | None = None,
) -> str | None:
    candidates = []
    for column in dataframe.columns:
        series = dataframe[column]
        if pd.api.types.is_datetime64_any_dtype(series) and series.dropna().nunique() >= 2:
            candidates.append((int(series.notna().sum()), column))
    candidates.sort(reverse=True)
    ranked_columns = [column for _, column in candidates]
    return pick_column_with_preferences(ranked_columns, used_datetime)


def pick_numeric_column(
    dataframe: pd.DataFrame,
    used_numeric: set[str] | None = None,
    exclude_columns: set[str] | None = None,
) -> str | None:
    exclude_columns = exclude_columns or set()
    candidates = [
        column for column in ranked_numeric_columns(dataframe) if column not in exclude_columns
    ]
    return pick_column_with_preferences(candidates, used_numeric)


def pick_summary_metric_column(
    dataframe: pd.DataFrame,
    used_numeric: set[str] | None = None,
    exclude_columns: set[str] | None = None,
) -> str | None:
    exclude_columns = exclude_columns or set()
    candidates = [
        column
        for column in ranked_summary_metric_columns(dataframe)
        if column not in exclude_columns
    ]
    if candidates:
        return pick_column_with_preferences(candidates, used_numeric)
    return pick_numeric_column(dataframe, used_numeric, exclude_columns)


def pick_scatter_columns(
    dataframe: pd.DataFrame,
    used_numeric: set[str] | None = None,
) -> list[str] | None:
    candidates = ranked_numeric_columns(dataframe)
    if len(candidates) < 2:
        return None

    used_numeric = used_numeric or set()
    correlation_matrix = dataframe[candidates[:8]].corr(numeric_only=True).abs()
    best_pair: tuple[float, tuple[str, str]] | None = None

    for index, column_a in enumerate(correlation_matrix.columns):
        for column_b in correlation_matrix.columns[index + 1 :]:
            correlation = correlation_matrix.loc[column_a, column_b]
            if pd.isna(correlation):
                continue

            bonus = 0.0
            if column_a not in used_numeric:
                bonus += 0.05
            if column_b not in used_numeric:
                bonus += 0.05

            score = float(correlation) + bonus
            if best_pair is None or score > best_pair[0]:
                best_pair = (score, (column_a, column_b))

    if best_pair:
        return list(best_pair[1])

    preferred = [column for column in candidates if column not in used_numeric]
    if len(preferred) >= 2:
        return preferred[:2]
    return candidates[:2]


def pick_box_plot_columns(
    dataframe: pd.DataFrame,
    used_numeric: set[str] | None = None,
    used_categorical: set[str] | None = None,
) -> tuple[str | None, str | None]:
    categorical_candidates = [
        column
        for column in ranked_categorical_columns(dataframe)
        if 2 <= int(dataframe[column].nunique(dropna=True)) <= 8
    ]
    numeric_column = pick_numeric_column(dataframe, used_numeric)
    categorical_column = pick_column_with_preferences(categorical_candidates, used_categorical)

    if numeric_column and categorical_column:
        return numeric_column, categorical_column
    if numeric_column:
        return numeric_column, None
    return None, None


def prepare_mean_series(
    dataframe: pd.DataFrame,
    category_column: str,
    numeric_column: str,
    max_items: int,
) -> pd.Series:
    grouped = (
        dataframe[[category_column, numeric_column]]
        .dropna()
        .groupby(category_column)[numeric_column]
        .mean()
        .sort_values(ascending=False)
        .head(max_items)
    )
    grouped.index = grouped.index.astype(str)
    return grouped


def prepare_time_series(
    dataframe: pd.DataFrame,
    datetime_column: str,
    numeric_column: str | None = None,
) -> tuple[pd.Series, str]:
    series = dataframe[datetime_column].dropna().sort_values()
    date_span = series.max() - series.min()
    frequency = "M" if date_span.days > 90 else "D"

    if numeric_column:
        grouped = (
            dataframe[[datetime_column, numeric_column]]
            .dropna()
            .assign(_period=lambda frame: frame[datetime_column].dt.to_period(frequency))
            .groupby("_period")[numeric_column]
            .mean()
            .sort_index()
        )
        metric_label = f"Average {numeric_column}"
    else:
        grouped = series.dt.to_period(frequency).value_counts().sort_index()
        metric_label = "Number of records"

    grouped.index = grouped.index.to_timestamp()
    return grouped, metric_label


def prepare_count_series(series: pd.Series, max_items: int, collapse_other: bool) -> pd.Series:
    counts = series.astype("string").fillna("Missing").value_counts(dropna=False)
    if collapse_other and len(counts) > max_items:
        top_counts = counts.iloc[: max_items - 1]
        other_total = int(counts.iloc[max_items - 1 :].sum())
        counts = pd.concat([top_counts, pd.Series({"Other": other_total})])
    else:
        counts = counts.head(max_items)
    counts.index = counts.index.astype(str)
    return counts


def save_bar_chart(
    dataframe: pd.DataFrame,
    charts_dir: Path,
    used_columns: dict[str, set[str]],
) -> dict[str, Any]:
    category_column = pick_bar_column(dataframe, used_columns["categorical"])
    numeric_column = pick_summary_metric_column(dataframe, used_columns["numeric"])

    if category_column and numeric_column:
        grouped = prepare_mean_series(dataframe, category_column, numeric_column, max_items=10)
        if grouped.empty:
            category_column = None
        else:
            figure_path = charts_dir / "bar_chart.png"

            fig, ax = plt.subplots(figsize=(10, 6))
            sns.barplot(
                x=grouped.values,
                y=grouped.index,
                hue=grouped.index,
                dodge=False,
                legend=False,
                palette="crest",
                ax=ax,
            )
            chart_title = f"Average {numeric_column} by {category_column}"
            ax.set_title(chart_title)
            ax.set_xlabel(f"Average {numeric_column}")
            ax.set_ylabel(category_column)
            fig.tight_layout()
            fig.savefig(figure_path, dpi=200, bbox_inches="tight")
            plt.close(fig)

            used_columns["categorical"].add(category_column)
            used_columns["numeric"].add(numeric_column)

            return {
                "chart_type": "bar",
                "status": "created",
                "column": category_column,
                "metric": numeric_column,
                "aggregation": "mean",
                "title": chart_title,
                "file": str(figure_path.resolve()),
            }

    column = pick_bar_column(dataframe, used_columns["categorical"])
    if not column:
        return {"chart_type": "bar", "status": "skipped", "reason": "No categorical column found."}

    counts = prepare_count_series(dataframe[column], max_items=10, collapse_other=False)
    figure_path = charts_dir / "bar_chart.png"

    fig, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(
        x=counts.values,
        y=counts.index,
        hue=counts.index,
        dodge=False,
        legend=False,
        palette="crest",
        ax=ax,
    )
    chart_title = f"Number of records by {column}"
    ax.set_title(chart_title)
    ax.set_xlabel("Number of records")
    ax.set_ylabel(column)
    fig.tight_layout()
    fig.savefig(figure_path, dpi=200, bbox_inches="tight")
    plt.close(fig)

    used_columns["categorical"].add(column)

    return {
        "chart_type": "bar",
        "status": "created",
        "column": column,
        "metric": "record_count",
        "aggregation": "count",
        "title": chart_title,
        "file": str(figure_path.resolve()),
    }


def save_pie_chart(
    dataframe: pd.DataFrame,
    charts_dir: Path,
    used_columns: dict[str, set[str]],
) -> dict[str, Any]:
    column = pick_pie_column(dataframe, used_columns["categorical"])
    if not column:
        return {
            "chart_type": "pie",
            "status": "skipped",
            "reason": "No categorical column with a small enough number of categories.",
        }

    counts = prepare_count_series(dataframe[column], max_items=6, collapse_other=True)
    figure_path = charts_dir / "pie_chart.png"

    fig, ax = plt.subplots(figsize=(8, 8))
    ax.pie(
        counts.values,
        labels=counts.index,
        autopct="%1.1f%%",
        startangle=140,
        wedgeprops={"linewidth": 1, "edgecolor": "white"},
    )
    chart_title = f"Share of records by {column}"
    ax.set_title(chart_title)
    fig.tight_layout()
    fig.savefig(figure_path, dpi=200, bbox_inches="tight")
    plt.close(fig)

    used_columns["categorical"].add(column)

    return {
        "chart_type": "pie",
        "status": "created",
        "column": column,
        "metric": "record_share",
        "aggregation": "count",
        "title": chart_title,
        "file": str(figure_path.resolve()),
    }


def save_line_chart(
    dataframe: pd.DataFrame,
    charts_dir: Path,
    used_columns: dict[str, set[str]],
) -> dict[str, Any]:
    column = pick_line_column(dataframe, used_columns["datetime"])
    if not column:
        return {
            "chart_type": "line",
            "status": "skipped",
            "reason": "No datetime column with enough values to plot a trend.",
        }

    numeric_column = pick_summary_metric_column(dataframe, used_columns["numeric"])
    time_series, metric_label = prepare_time_series(dataframe, column, numeric_column)
    if time_series.empty and numeric_column:
        numeric_column = None
        time_series, metric_label = prepare_time_series(dataframe, column, numeric_column)
    x_values = time_series.index
    figure_path = charts_dir / "line_chart.png"

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(x_values, time_series.values, marker="o", linewidth=2)
    if numeric_column:
        chart_title = f"Average {numeric_column} over time using {column}"
    else:
        chart_title = f"Number of records over time using {column}"
    ax.set_title(chart_title)
    ax.set_xlabel("Time")
    ax.set_ylabel(metric_label)
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    fig.savefig(figure_path, dpi=200, bbox_inches="tight")
    plt.close(fig)

    used_columns["datetime"].add(column)
    if numeric_column:
        used_columns["numeric"].add(numeric_column)

    return {
        "chart_type": "line",
        "status": "created",
        "column": column,
        "metric": numeric_column or "record_count",
        "aggregation": "mean" if numeric_column else "count",
        "title": chart_title,
        "file": str(figure_path.resolve()),
    }


def save_scatter_plot(
    dataframe: pd.DataFrame,
    charts_dir: Path,
    used_columns: dict[str, set[str]],
) -> dict[str, Any]:
    numeric_columns = pick_scatter_columns(dataframe, used_columns["numeric"])
    if not numeric_columns or len(numeric_columns) < 2:
        return {
            "chart_type": "scatter",
            "status": "skipped",
            "reason": "Need at least two numeric columns for a scatter plot.",
        }

    x_column, y_column = numeric_columns[:2]
    plot_frame = dataframe[[x_column, y_column]].dropna()
    if plot_frame.empty:
        return {
            "chart_type": "scatter",
            "status": "skipped",
            "reason": "Selected numeric columns do not have enough non-null values.",
        }

    if len(plot_frame) > 5000:
        plot_frame = plot_frame.sample(5000, random_state=42)

    figure_path = charts_dir / "scatter_plot.png"

    fig, ax = plt.subplots(figsize=(10, 6))
    sns.scatterplot(
        data=plot_frame,
        x=x_column,
        y=y_column,
        alpha=0.55,
        s=40,
        ax=ax,
    )
    chart_title = f"{y_column} versus {x_column}"
    ax.set_title(chart_title)
    ax.set_xlabel(x_column)
    ax.set_ylabel(y_column)
    fig.tight_layout()
    fig.savefig(figure_path, dpi=200, bbox_inches="tight")
    plt.close(fig)

    used_columns["numeric"].update([x_column, y_column])

    return {
        "chart_type": "scatter",
        "status": "created",
        "columns": [x_column, y_column],
        "metric": [x_column, y_column],
        "title": chart_title,
        "file": str(figure_path.resolve()),
    }


def save_histogram(
    dataframe: pd.DataFrame,
    charts_dir: Path,
    used_columns: dict[str, set[str]],
) -> dict[str, Any]:
    column = pick_numeric_column(dataframe, used_columns["numeric"])
    if not column:
        return {
            "chart_type": "histogram",
            "status": "skipped",
            "reason": "No numeric column found for a histogram.",
        }

    series = dataframe[column].dropna()
    if series.empty:
        return {
            "chart_type": "histogram",
            "status": "skipped",
            "reason": "Selected numeric column does not have values to plot.",
        }

    figure_path = charts_dir / "histogram.png"

    fig, ax = plt.subplots(figsize=(10, 6))
    sns.histplot(series, bins=30, kde=True, color="#2a9d8f", ax=ax)
    chart_title = f"Distribution of {column}"
    ax.set_title(chart_title)
    ax.set_xlabel(column)
    ax.set_ylabel("Number of records")
    fig.tight_layout()
    fig.savefig(figure_path, dpi=200, bbox_inches="tight")
    plt.close(fig)

    used_columns["numeric"].add(column)

    return {
        "chart_type": "histogram",
        "status": "created",
        "column": column,
        "metric": column,
        "title": chart_title,
        "file": str(figure_path.resolve()),
    }


def save_box_plot(
    dataframe: pd.DataFrame,
    charts_dir: Path,
    used_columns: dict[str, set[str]],
) -> dict[str, Any]:
    numeric_column, categorical_column = pick_box_plot_columns(
        dataframe,
        used_columns["numeric"],
        used_columns["categorical"],
    )
    if not numeric_column:
        return {
            "chart_type": "box",
            "status": "skipped",
            "reason": "No numeric column found for a box plot.",
        }

    figure_path = charts_dir / "box_plot.png"

    if categorical_column:
        plot_frame = dataframe[[categorical_column, numeric_column]].dropna()
        if plot_frame.empty:
            categorical_column = None
        else:
            top_categories = (
                plot_frame[categorical_column].astype("string").value_counts().head(6).index
            )
            plot_frame = plot_frame[
                plot_frame[categorical_column].astype("string").isin(top_categories)
            ]

            fig, ax = plt.subplots(figsize=(10, 6))
            sns.boxplot(
                data=plot_frame,
                x=categorical_column,
                y=numeric_column,
                color="#f4a261",
                ax=ax,
            )
            chart_title = f"Distribution of {numeric_column} across {categorical_column}"
            ax.set_title(chart_title)
            ax.set_xlabel(categorical_column)
            ax.set_ylabel(numeric_column)
            ax.tick_params(axis="x", rotation=20)
            fig.tight_layout()
            fig.savefig(figure_path, dpi=200, bbox_inches="tight")
            plt.close(fig)

            used_columns["numeric"].add(numeric_column)
            used_columns["categorical"].add(categorical_column)

            return {
                "chart_type": "box",
                "status": "created",
                "column": numeric_column,
                "group_by": categorical_column,
                "metric": numeric_column,
                "title": chart_title,
                "file": str(figure_path.resolve()),
            }

    series = dataframe[numeric_column].dropna()
    if series.empty:
        return {
            "chart_type": "box",
            "status": "skipped",
            "reason": "Selected numeric column does not have values to plot.",
        }

    fig, ax = plt.subplots(figsize=(10, 4))
    sns.boxplot(x=series, color="#f4a261", ax=ax)
    chart_title = f"Outliers and spread of {numeric_column}"
    ax.set_title(chart_title)
    ax.set_xlabel(numeric_column)
    fig.tight_layout()
    fig.savefig(figure_path, dpi=200, bbox_inches="tight")
    plt.close(fig)

    used_columns["numeric"].add(numeric_column)

    return {
        "chart_type": "box",
        "status": "created",
        "column": numeric_column,
        "metric": numeric_column,
        "title": chart_title,
        "file": str(figure_path.resolve()),
    }


def save_correlation_heatmap(dataframe: pd.DataFrame, charts_dir: Path) -> dict[str, Any]:
    numeric_columns = ranked_numeric_columns(dataframe)[:8]
    if len(numeric_columns) < 2:
        return {
            "chart_type": "heatmap",
            "status": "skipped",
            "reason": "Need at least two numeric columns for a correlation heatmap.",
        }

    correlation_matrix = dataframe[numeric_columns].corr(numeric_only=True)
    figure_path = charts_dir / "correlation_heatmap.png"

    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(
        correlation_matrix,
        annot=True,
        cmap="coolwarm",
        fmt=".2f",
        linewidths=0.5,
        ax=ax,
    )
    ax.set_title("Correlation heatmap")
    fig.tight_layout()
    fig.savefig(figure_path, dpi=200, bbox_inches="tight")
    plt.close(fig)

    return {
        "chart_type": "heatmap",
        "status": "created",
        "columns": numeric_columns,
        "file": str(figure_path.resolve()),
    }


def generate_visualizations(dataframe: pd.DataFrame, charts_dir: Path) -> list[dict[str, Any]]:
    charts_dir.mkdir(parents=True, exist_ok=True)
    used_columns = {
        "numeric": set(),
        "categorical": set(),
        "datetime": set(),
    }
    chart_results = [
        save_bar_chart(dataframe, charts_dir, used_columns),
        save_pie_chart(dataframe, charts_dir, used_columns),
        save_line_chart(dataframe, charts_dir, used_columns),
        save_scatter_plot(dataframe, charts_dir, used_columns),
        save_histogram(dataframe, charts_dir, used_columns),
        save_box_plot(dataframe, charts_dir, used_columns),
        save_correlation_heatmap(dataframe, charts_dir),
    ]
    return chart_results


def build_analysis_summary(
    dataframe: pd.DataFrame,
    source_metadata: dict[str, Any],
    converted_datetime_columns: list[str],
    chart_results: list[dict[str, Any]],
) -> dict[str, Any]:
    column_summary = build_column_summary(dataframe)
    analysis_summary = {
        "dataset_overview": {
            "rows": int(dataframe.shape[0]),
            "columns": int(dataframe.shape[1]),
            "total_cells": int(dataframe.shape[0] * dataframe.shape[1]),
            "duplicate_rows": int(dataframe.duplicated().sum()),
        },
        "source_metadata": source_metadata,
        "converted_datetime_columns": converted_datetime_columns,
        "column_summary": column_summary,
        "missing_values_by_column": {
            column: int(count) for column, count in dataframe.isna().sum().items()
        },
        "unique_values_by_column": {
            column: int(count)
            for column, count in dataframe.nunique(dropna=True).items()
        },
        "numeric_patterns": build_numeric_patterns(dataframe),
        "categorical_patterns": build_categorical_patterns(dataframe),
        "datetime_patterns": build_datetime_patterns(dataframe),
        "strongest_correlations": build_correlation_summary(dataframe),
        "visualizations": chart_results,
    }
    return analysis_summary


def build_markdown_report(summary: dict[str, Any]) -> str:
    overview = summary["dataset_overview"]
    source = summary["source_metadata"]
    lines = [
        "# Dataset Analysis Report",
        "",
        "## Dataset Overview",
        f"- Source file: `{source['source_name']}`",
        f"- Source path: `{source['source_path']}`",
        f"- Rows: {overview['rows']}",
        f"- Columns: {overview['columns']}",
        f"- Total cells: {overview['total_cells']}",
        f"- Duplicate rows: {overview['duplicate_rows']}",
        "",
        "## Column Structure",
        "| Column | Role | Data Type | Non-null | Missing | Unique | Mean |",
        "| --- | --- | --- | ---: | ---: | ---: | ---: |",
    ]

    for item in summary["column_summary"]:
        mean_value = "" if item["mean"] is None else item["mean"]
        lines.append(
            f"| {item['column_name']} | {item['inferred_role']} | {item['data_type']} | "
            f"{item['non_null_values']} | {item['missing_values']} | {item['unique_values']} | {mean_value} |"
        )

    lines.extend(
        [
            "",
            "## Missing Values",
        ]
    )
    for column, count in summary["missing_values_by_column"].items():
        lines.append(f"- {column}: {count}")

    lines.extend(
        [
            "",
            "## Numeric Highlights",
        ]
    )
    for item in summary["numeric_patterns"][:10]:
        lines.append(
            f"- {item['column_name']}: mean={item['mean']}, median={item['median']}, "
            f"min={item['min']}, max={item['max']}, outliers(IQR)={item['outlier_count_iqr']}"
        )

    lines.extend(
        [
            "",
            "## Categorical Highlights",
        ]
    )
    for item in summary["categorical_patterns"][:8]:
        top_values = ", ".join(
            f"{value['value']} ({value['count']})" for value in item["top_values"]
        )
        lines.append(
            f"- {item['column_name']}: {item['unique_values']} unique values. Top values: {top_values}"
        )

    if summary["datetime_patterns"]:
        lines.extend(
            [
                "",
                "## Datetime Highlights",
            ]
        )
        for item in summary["datetime_patterns"]:
            lines.append(
                f"- {item['column_name']}: {item['start']} to {item['end']} "
                f"across {item['unique_dates']} unique dates"
            )

    if summary["strongest_correlations"]:
        lines.extend(
            [
                "",
                "## Strongest Correlations",
            ]
        )
        for item in summary["strongest_correlations"]:
            lines.append(
                f"- {item['column_a']} vs {item['column_b']}: correlation={item['correlation']}"
            )

    lines.extend(
        [
            "",
            "## Visualizations",
        ]
    )
    for chart in summary["visualizations"]:
        if chart["status"] == "created":
            title = chart.get("title")
            if title:
                lines.append(
                    f"- {chart['chart_type']} chart created for `{title}`: `{chart['file']}`"
                )
            else:
                lines.append(f"- {chart['chart_type']} chart created: `{chart['file']}`")
        else:
            lines.append(f"- {chart['chart_type']} chart skipped: {chart['reason']}")

    return "\n".join(lines) + "\n"


def write_summary_files(summary: dict[str, Any], output_dir: Path) -> dict[str, Path]:
    summary_path = output_dir / "analysis_summary.json"
    column_summary_path = output_dir / "column_summary.csv"
    report_path = output_dir / "analysis_report.md"

    with summary_path.open("w", encoding="utf-8") as file:
        json.dump(summary, file, indent=2, default=safe_value)

    pd.DataFrame(summary["column_summary"]).to_csv(column_summary_path, index=False)
    report_path.write_text(build_markdown_report(summary), encoding="utf-8")

    return {
        "summary_json": summary_path,
        "column_csv": column_summary_path,
        "report_md": report_path,
    }


def analyze_dataset(dataset_path: str | Path, output_dir: str | Path | None = None) -> dict[str, Any]:
    dataframe, source_metadata = load_dataset(dataset_path)
    dataframe, converted_datetime_columns = convert_datetime_columns(dataframe)

    if output_dir is None:
        dataset_name = Path(source_metadata.get("zip_member", source_metadata["source_name"])).stem
        output_dir = PROJECT_ROOT / "outputs" / dataset_name
    else:
        output_dir = Path(output_dir)

    output_dir.mkdir(parents=True, exist_ok=True)
    charts_dir = output_dir / "charts"

    chart_results = generate_visualizations(dataframe, charts_dir)
    summary = build_analysis_summary(
        dataframe=dataframe,
        source_metadata=source_metadata,
        converted_datetime_columns=converted_datetime_columns,
        chart_results=chart_results,
    )
    saved_files = write_summary_files(summary, output_dir)

    return {
        "output_dir": str(output_dir.resolve()),
        "summary": summary,
        "saved_files": {name: str(path.resolve()) for name, path in saved_files.items()},
    }


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Analyze dataset structure, patterns, and visualizations."
    )
    parser.add_argument(
        "dataset_path",
        help="Path to the dataset file. Supported: CSV, TSV, JSON, XLSX, XLS, ZIP.",
    )
    parser.add_argument(
        "--output-dir",
        help="Optional output folder for reports and charts.",
    )
    return parser


def main() -> None:
    parser = build_argument_parser()
    args = parser.parse_args()
    result = analyze_dataset(args.dataset_path, args.output_dir)
    print(json.dumps(result, indent=2, default=safe_value))


if __name__ == "__main__":
    main()
