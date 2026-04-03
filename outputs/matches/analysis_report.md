# Dataset Analysis Report

## Dataset Overview
- Source file: `matches.csv`
- Source path: `C:\Users\shash\Downloads\matches.csv`
- Rows: 636
- Columns: 18
- Total cells: 11448
- Duplicate rows: 0

## Column Structure
| Column | Role | Data Type | Non-null | Missing | Unique | Mean |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| id | numeric | int64 | 636 | 0 | 636 | 318.5 |
| season | numeric | int64 | 636 | 0 | 10 | 2012.4906 |
| city | categorical | object | 629 | 7 | 30 |  |
| date | text | object | 636 | 0 | 450 |  |
| team1 | categorical | object | 636 | 0 | 14 |  |
| team2 | categorical | object | 636 | 0 | 14 |  |
| toss_winner | categorical | object | 636 | 0 | 14 |  |
| toss_decision | categorical | object | 636 | 0 | 2 |  |
| result | categorical | object | 636 | 0 | 3 |  |
| dl_applied | numeric | int64 | 636 | 0 | 2 | 0.0252 |
| winner | categorical | object | 633 | 3 | 14 |  |
| win_by_runs | numeric | int64 | 636 | 0 | 86 | 13.6824 |
| win_by_wickets | numeric | int64 | 636 | 0 | 11 | 3.3726 |
| player_of_match | text | object | 633 | 3 | 201 |  |
| venue | text | object | 636 | 0 | 35 |  |
| umpire1 | text | object | 635 | 1 | 44 |  |
| umpire2 | text | object | 635 | 1 | 45 |  |
| umpire3 | numeric | float64 | 0 | 636 | 0 |  |

## Missing Values
- id: 0
- season: 0
- city: 7
- date: 0
- team1: 0
- team2: 0
- toss_winner: 0
- toss_decision: 0
- result: 0
- dl_applied: 0
- winner: 3
- win_by_runs: 0
- win_by_wickets: 0
- player_of_match: 3
- venue: 0
- umpire1: 1
- umpire2: 1
- umpire3: 636

## Numeric Highlights
- id: mean=318.5, median=318.5, min=1, max=636, outliers(IQR)=0
- season: mean=2012.4906, median=2012.0, min=2008, max=2017, outliers(IQR)=0
- dl_applied: mean=0.0252, median=0.0, min=0, max=1, outliers(IQR)=0
- win_by_runs: mean=13.6824, median=0.0, min=0, max=146, outliers(IQR)=47
- win_by_wickets: mean=3.3726, median=4.0, min=0, max=10, outliers(IQR)=0

## Categorical Highlights
- toss_decision: 2 unique values. Top values: field (363), bat (273)
- result: 3 unique values. Top values: normal (626), tie (7), no result (3)
- team1: 14 unique values. Top values: Mumbai Indians (82), Kings XI Punjab (77), Chennai Super Kings (77), Royal Challengers Bangalore (70), Kolkata Knight Riders (68)
- team2: 14 unique values. Top values: Delhi Daredevils (84), Royal Challengers Bangalore (82), Kolkata Knight Riders (80), Mumbai Indians (75), Kings XI Punjab (71)
- toss_winner: 14 unique values. Top values: Mumbai Indians (85), Kolkata Knight Riders (78), Delhi Daredevils (72), Royal Challengers Bangalore (70), Kings XI Punjab (68)
- winner: 14 unique values. Top values: Mumbai Indians (92), Chennai Super Kings (79), Kolkata Knight Riders (77), Royal Challengers Bangalore (73), Kings XI Punjab (70)
- city: 30 unique values. Top values: Mumbai (85), Bangalore (66), Kolkata (61), Delhi (60), Hyderabad (49)
- venue: 35 unique values. Top values: M Chinnaswamy Stadium (66), Eden Gardens (61), Feroz Shah Kotla (60), Wankhede Stadium (57), Rajiv Gandhi International Stadium, Uppal (49)

## Strongest Correlations
- win_by_runs vs win_by_wickets: correlation=-0.5652
- season vs id: correlation=0.4711
- dl_applied vs id: correlation=0.0243
- win_by_runs vs season: correlation=-0.0168
- win_by_wickets vs id: correlation=-0.0155
- win_by_wickets vs dl_applied: correlation=-0.0116
- win_by_runs vs dl_applied: correlation=-0.0109
- win_by_runs vs id: correlation=-0.0103
- season vs dl_applied: correlation=0.0042
- win_by_wickets vs season: correlation=-0.0007

## Visualizations
- bar chart created for `Average win_by_runs by toss_decision`: `C:\Users\shash\OneDrive\Documents\New project\project 1 bugendaitech\outputs\matches\charts\bar_chart.png`
- pie chart created for `Share of records by result`: `C:\Users\shash\OneDrive\Documents\New project\project 1 bugendaitech\outputs\matches\charts\pie_chart.png`
- line chart skipped: No datetime column with enough values to plot a trend.
- scatter chart created for `win_by_wickets versus win_by_runs`: `C:\Users\shash\OneDrive\Documents\New project\project 1 bugendaitech\outputs\matches\charts\scatter_plot.png`
- histogram chart created for `Distribution of season`: `C:\Users\shash\OneDrive\Documents\New project\project 1 bugendaitech\outputs\matches\charts\histogram.png`
- box chart created for `Distribution of dl_applied across toss_decision`: `C:\Users\shash\OneDrive\Documents\New project\project 1 bugendaitech\outputs\matches\charts\box_plot.png`
- heatmap chart created: `C:\Users\shash\OneDrive\Documents\New project\project 1 bugendaitech\outputs\matches\charts\correlation_heatmap.png`
