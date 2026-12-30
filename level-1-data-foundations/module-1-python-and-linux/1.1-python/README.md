# 1.1-python

## Overview
A schema-driven CSV data cleaning and transformation pipeline built in Python using `pandas`. The `data_clean` class reads messy CSV files, applies pre-parse regex fixes, standardizes column headers, flattens nested JSON string columns, executes chained string transformations, enforces destination data types (including timezone-localized timestamps), and exports the cleaned dataset to ISO-formatted JSON.

## Features
- **Pre-Parse Regex Cleaning:** Cleans raw text before CSV parsing (e.g., removing thousand-separator commas inside numeric strings so `pd.read_csv` does not split them across columns).
- **Configurable CSV Parsing:** Dynamically passes `header`, `sep`, `quotechar`, and `skipinitialspace` rules from the schema dictionary.
- **Column Standardization:** Strips whitespace from headers and renames columns using `source_destination_mapping`.
- **Nested JSON Flattening (`json_transform`):** Cleans malformed JSON strings, parses them into dictionaries, normalizes nested keys via `pd.json_normalize()`, and prefixes flattened columns (e.g., `profile_metadata.tier`).
- **Chained Column Transformations (`transform`):** Safely evaluates configured string transformation pipelines on target columns.
- **Strict Type Enforcement (`Datatype_convertion`):** Casts columns to `int64`/`Int64`, `float64`/`Float64`, `bool`/`boolean`, and `datetime64` with `tz_localize` support (e.g., `Asia/Kolkata`).
- **JSON Export:** Automatically creates target directories if missing and exports records in indented, UTF-8, ISO-8601 JSON format.


## How to Update the Schema
To adapt the pipeline for new columns, rules, or datasets, update the `customer_schema` dictionary using the three sections below:

1. **Map New Columns (`source_destination_mapping`)**
   Add `"Raw CSV Header": "standardized_column_name"` pairs to rename incoming headers:
   ```python
   "source_destination_mapping": {
       "Customer ID": "customer_id",
       "New CSV Column": "new_column_name"
   }
   ```

2. **Set Output Data Types (`destination_schema`)**
   Define the target type for every output column (including flattened JSON fields using `parent.child` notation):
   ```python
   "destination_schema": {
       "customer_id": "int64",          # Supports int64, Int64, float64, Float64, bool, boolean, object
       "signup_date": "datetime64",     # Requires matching format in rules["date_time_format"]
       "profile_metadata.tier": "object"
   }
   ```

3. **Configure Cleaning & Parsing Rules (`rules`)**
   * **CSV Parsing:** Adjust `header`, `sep`, `quotechar`, or `skipinitialspace`.
   * **Pre-Parse Regex (`pre_parse_regex`):** Pass `[r"pattern", "replacement"]` to clean raw text before CSV parsing.
   * **Column String Transforms (`transform`):** Map a column name to a tuple/list of chained `pandas.Series` string methods (use `.str.` accessors):
     ```python
     "transform": {
         "purchase_amount": ('.str.replace(" ", "", regex=False)',)
     }
     ```
   * **Nested JSON Flattening (`json_transform`):** Add a column containing JSON strings to clean and expand its keys into `column.key` columns:
     ```python
     "json_transform": {
         "profile_metadata": (
             '.str.strip()',
             '.str.strip(\'"\')',
             '.str.replace(\'""\', \'"\', regex=False)'
         )
     }
     ```
   * **Dates & Timezones:** Update `date_time_format` (e.g., `"%Y-%m-%d"`) and `date_time_localization` (e.g., `"Asia/Kolkata"`) for `datetime64` columns.

---

## How to Run
1. **Install Dependencies**
   ```bash
   pip install pandas
   ```

2. **Verify Input & Output Paths**
   Update `source_path` and `destination_path` in the script to point to your CSV input and desired JSON output location:
   ```python
   source_path = "SampleData/Customer.csv"
   destination_path = "SampleData/Customer.json"
   ```

3. **Execute the Script**
   Run the script from your project directory:
   ```bash
   python python data_cleaning_script.py
   ```
   *(Set `source1.transform(Save_json=True)` to export the cleaned DataFrame to JSON; output folders are created automatically.)*


## Tasks
- [X] Complete assignment
- [X] Add notes
- [X] Submit for review
