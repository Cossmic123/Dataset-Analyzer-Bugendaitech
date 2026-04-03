# Dataset Analysis Report

## Dataset Overview
- Source file: `archive.zip`
- Source path: `C:\Users\shash\Downloads\archive.zip`
- Rows: 48895
- Columns: 16
- Total cells: 782320
- Duplicate rows: 0

## Column Structure
| Column | Role | Data Type | Non-null | Missing | Unique | Mean |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| id | numeric | int64 | 48895 | 0 | 48895 | 19017143.2362 |
| name | text | object | 48879 | 16 | 47905 |  |
| host_id | numeric | int64 | 48895 | 0 | 37457 | 67620010.6466 |
| host_name | text | object | 48874 | 21 | 11452 |  |
| neighbourhood_group | categorical | object | 48895 | 0 | 5 |  |
| neighbourhood | categorical | object | 48895 | 0 | 221 |  |
| latitude | numeric | float64 | 48895 | 0 | 19048 | 40.7289 |
| longitude | numeric | float64 | 48895 | 0 | 14718 | -73.9522 |
| room_type | categorical | object | 48895 | 0 | 3 |  |
| price | numeric | int64 | 48895 | 0 | 674 | 152.7207 |
| minimum_nights | numeric | int64 | 48895 | 0 | 109 | 7.03 |
| number_of_reviews | numeric | int64 | 48895 | 0 | 394 | 23.2745 |
| last_review | datetime | datetime64[ns] | 38843 | 10052 | 1764 |  |
| reviews_per_month | numeric | float64 | 38843 | 10052 | 937 | 1.3732 |
| calculated_host_listings_count | numeric | int64 | 48895 | 0 | 47 | 7.144 |
| availability_365 | numeric | int64 | 48895 | 0 | 366 | 112.7813 |

## Missing Values
- id: 0
- name: 16
- host_id: 0
- host_name: 21
- neighbourhood_group: 0
- neighbourhood: 0
- latitude: 0
- longitude: 0
- room_type: 0
- price: 0
- minimum_nights: 0
- number_of_reviews: 0
- last_review: 10052
- reviews_per_month: 10052
- calculated_host_listings_count: 0
- availability_365: 0

## Numeric Highlights
- id: mean=19017143.2362, median=19677284.0, min=2539, max=36487245, outliers(IQR)=0
- host_id: mean=67620010.6466, median=30793816.0, min=2438, max=274321313, outliers(IQR)=1526
- latitude: mean=40.7289, median=40.7231, min=40.4998, max=40.9131, outliers(IQR)=425
- longitude: mean=-73.9522, median=-73.9557, min=-74.2444, max=-73.713, outliers(IQR)=2833
- price: mean=152.7207, median=106.0, min=0, max=10000, outliers(IQR)=2972
- minimum_nights: mean=7.03, median=3.0, min=1, max=1250, outliers(IQR)=6607
- number_of_reviews: mean=23.2745, median=5.0, min=0, max=629, outliers(IQR)=6021
- reviews_per_month: mean=1.3732, median=0.72, min=0.01, max=58.5, outliers(IQR)=1793
- calculated_host_listings_count: mean=7.144, median=1.0, min=1, max=327, outliers(IQR)=7081
- availability_365: mean=112.7813, median=45.0, min=0, max=365, outliers(IQR)=0

## Categorical Highlights
- room_type: 3 unique values. Top values: Entire home/apt (25409), Private room (22326), Shared room (1160)
- neighbourhood_group: 5 unique values. Top values: Manhattan (21661), Brooklyn (20104), Queens (5666), Bronx (1091), Staten Island (373)
- neighbourhood: 221 unique values. Top values: Williamsburg (3920), Bedford-Stuyvesant (3714), Harlem (2658), Bushwick (2465), Upper West Side (1971)
- host_name: 11452 unique values. Top values: Michael (417), David (403), Sonder (NYC) (327), John (294), Alex (279)
- name: 47905 unique values. Top values: Hillside Hotel (18), Home away from home (17), Missing (16), New york Multi-unit building (16), Brooklyn Apartment (12)

## Datetime Highlights
- last_review: 2011-03-28T00:00:00 to 2019-07-08T00:00:00 across 1764 unique dates

## Strongest Correlations
- reviews_per_month vs number_of_reviews: correlation=0.5499
- calculated_host_listings_count vs availability_365: correlation=0.2257
- reviews_per_month vs availability_365: correlation=0.1858
- number_of_reviews vs availability_365: correlation=0.172
- price vs longitude: correlation=-0.15
- reviews_per_month vs longitude: correlation=0.1459
- minimum_nights vs availability_365: correlation=0.1443
- calculated_host_listings_count vs minimum_nights: correlation=0.128
- reviews_per_month vs minimum_nights: correlation=-0.1217
- calculated_host_listings_count vs longitude: correlation=-0.1147

## Visualizations
- bar chart created for `Average price by room_type`: `C:\Users\shash\OneDrive\Documents\New project\project 1 bugendaitech\outputs\AB_NYC_2019_chart_update_v2b\charts\bar_chart.png`
- pie chart created for `Share of records by neighbourhood_group`: `C:\Users\shash\OneDrive\Documents\New project\project 1 bugendaitech\outputs\AB_NYC_2019_chart_update_v2b\charts\pie_chart.png`
- line chart created for `Average reviews_per_month over time using last_review`: `C:\Users\shash\OneDrive\Documents\New project\project 1 bugendaitech\outputs\AB_NYC_2019_chart_update_v2b\charts\line_chart.png`
- scatter chart created for `number_of_reviews versus reviews_per_month`: `C:\Users\shash\OneDrive\Documents\New project\project 1 bugendaitech\outputs\AB_NYC_2019_chart_update_v2b\charts\scatter_plot.png`
- histogram chart created for `Distribution of calculated_host_listings_count`: `C:\Users\shash\OneDrive\Documents\New project\project 1 bugendaitech\outputs\AB_NYC_2019_chart_update_v2b\charts\histogram.png`
- box chart created for `Distribution of minimum_nights across room_type`: `C:\Users\shash\OneDrive\Documents\New project\project 1 bugendaitech\outputs\AB_NYC_2019_chart_update_v2b\charts\box_plot.png`
- heatmap chart created: `C:\Users\shash\OneDrive\Documents\New project\project 1 bugendaitech\outputs\AB_NYC_2019_chart_update_v2b\charts\correlation_heatmap.png`
