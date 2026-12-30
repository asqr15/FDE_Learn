import io
import re
from pathlib import Path
import pandas as pd
import json


class data_clean:
    def __init__(self, source_path, schema, destination_path, ):
        self.Source_path = source_path
        self.destination_path = destination_path
        self.schema = schema


    def get_source_path(self):
        self.file_location = Path(self.Source_path.strip().strip('"').strip("'"))
        csv_rules_kwargs = {'index_col':False}
        if not self.file_location.exists():
            return(f"File not found: {self.file_location}")
        else:
            with open(self.file_location, 'r', encoding = 'utf8') as file:
                raw_text = file.read()
            for keywords in self.schema['rules']:
                if keywords in ('pre_parse_regex'):
                    raw_text = re.sub(self.schema['rules'][keywords][0], self.schema['rules'][keywords][1], raw_text)
            for keywords in self.schema['rules']:
                if keywords in ('header','sep','quotechar','skipinitialspace') and self.schema['rules'][keywords]  != False:
                    csv_rules_kwargs[keywords] = self.schema['rules'][keywords]
            self.data_frame = pd.read_csv(io.StringIO(raw_text), **csv_rules_kwargs)
            return(self.data_frame)

    def Naming_standardization(self):
        self.data_frame.columns = self.data_frame.columns.str.strip()
        self.data_frame = self.data_frame.rename(columns = self.schema['source_destination_mapping'])
        return(self.data_frame)

    def apply_transform(self):
        def to_dict(val):
            if val is None or pd.isna(val):
                    return {}
            text = str(val).strip()
            if not text or text in ("nan", "None", "<NA>"):
                    return {}
            try:
                return json.loads(text)
            except json.JSONDecodeError:
                return {}
        json_rules = self.schema.get("rules", {}).get("json_transform", {})
        for col,steps in json_rules .items():
            if col not in self.data_frame.columns:
                continue
            chained_methods = "".join(steps) if isinstance(steps, (tuple, list)) else steps
            series = self.data_frame[col].astype(str)
            cleaned_series = eval(f"series{chained_methods}", {"__builtins__": {}}, {"series": series}) #"__builtins__":{} prevents from malicious injections while user provide schema
            parsed_dicts = cleaned_series.apply(to_dict)
            flat_df = pd.json_normalize(parsed_dicts).add_prefix(f"{col}.")
            flat_df.index = self.data_frame.index
            self.data_frame = pd.concat([self.data_frame.drop(columns=[col]), flat_df],axis=1)

        transform_rules = self.schema.get("rules", {}).get("transform", {})
        for col, steps in transform_rules.items():
            if col not in self.data_frame.columns:
                continue
            chained_methods = "".join(steps) if isinstance(steps, (tuple, list)) else steps
            series = self.data_frame[col].astype(str)
            cleaned_series = eval(f"series{chained_methods}", {"__builtins__": {}}, {"series": series}) #"__builtins__":{} prevents from malicious injections while user 
            self.data_frame[col] = cleaned_series
        return (self.data_frame)

    def Datatype_convertion(self):
        rules = self.schema.get("rules", {})
        dt_formats = rules.get("date_time_format", {})
        dt_tz = rules.get("date_time_localization", {})
        bool_map = {
            "true": True, "1": True, "yes": True, "y": True,
            "false": False, "0": False, "no": False, "n": False,
        }
        
        for col, dtype in self.schema.get("destination_schema", {}).items():
            if col not in self.data_frame.columns:
                continue
            s = self.data_frame[col]
            if dtype in ("int64", "Int64"):
                cleaned = s.astype("string").str.strip().str.replace(",", "", regex=False)
                num = pd.to_numeric(cleaned, errors="coerce")
                self.data_frame[col] = num.astype("Int64") if dtype == "Int64" else num
            elif dtype in ("float64", "Float64"):
                cleaned = s.astype("string").str.strip().str.replace(",", "", regex=False)
                num = pd.to_numeric(cleaned, errors="coerce")
                self.data_frame[col] = num.astype("Float64") if dtype == "Float64" else num
            elif dtype in ("bool", "boolean"):
                mapped = s.astype("string").str.strip().str.lower().map(bool_map)
                self.data_frame[col] = mapped.astype("boolean") if dtype == "boolean" else mapped
            elif str(dtype).startswith("datetime64"):
                dt = pd.to_datetime(s.astype("string").str.strip(), format=dt_formats.get(col), errors="coerce")
                if col in dt_tz:
                    dt = dt.dt.tz_localize(dt_tz[col], ambiguous="NaT", nonexistent="shift_forward")
                self.data_frame[col] = dt
            else:
                self.data_frame[col] = s.astype(dtype)
        return self.data_frame

    def save_as_json(self):
        out_file = Path(str(self.destination_path).strip().strip('"').strip("'"))
        out_file.parent.mkdir(parents=True, exist_ok=True)  # Creates folder if it doesn't exist

        self.data_frame.to_json(
            out_file,
            orient="records", 
            indent=4, 
            date_format="iso",
            force_ascii=False 
        )
        return out_file

    def transform(self, Save_json = False):
        dataframe = self.get_source_path()
        name_normalized = self.Naming_standardization()
        apply_transform = self.apply_transform()
        Datatype_convertion =self.Datatype_convertion()
        if Save_json:
            save_as_json = self.save_as_json()
            print(f"File Saved in: {save_as_json}")
        return Datatype_convertion





customer_schema = {
    "source_destination_mapping" : {
        "Customer ID" : "customer_id",
        "Full Name" : "full_name",
        "Age" : "age",
        "Purchase Amount" : "purchase_amount",
        "Signup Date" : "signup_date",
        "Is Active" : "is_active",
        "City" : "city",
        "Profile Metadata" : "profile_metadata"
    },
    "destination_schema" : {
        "customer_id" : "int64",
        "full_name" : "object",
        "age" : "int64",
        "purchase_amount" : "float64",
        "signup_date" : "datetime64",
        "is_active" : "bool",
        "city" : "object",
        "profile_metadata.tier" : "object",
        "profile_metadata.points" : "int64"
    },
    "rules" : {
        "header" : 0,
        "sep" : ",",
        "quotechar" : False,
        "skipinitialspace" : True,
        "primary_key" : ["customer_id"],
        "date_time_format" : {"signup_date" : "%Y-%m-%d"},
        "date_time_localization" : {"signup_date" : "Asia/Kolkata"},
        "pre_parse_regex" : ["(?<=\\d),(?=\\d{3}\\b)", ""],
        "transform" : {"purchase_amount": (".replace(\" \", \"\")" ) },
        "json_transform": {"profile_metadata" : ('.str.strip()', 
                                                 '.str.strip(\'"\')',
                                                 '.str.replace(\'""\', \'"\', regex=False)',
                                                 '.str.replace(r\'("\\s*)\\s+(")\', r\'\\1, \\2\', regex=True)')}
    }
}

# source_path = "C:\\Users\\DELL\\Downloads\\FDE_Learn\\Python\\1_1_data_cleaning_script\\SampleData\\Customer.csv"
# destination_path = "C:\\Users\\DELL\\Downloads\\FDE_Learn\\Python\\1_1_data_cleaning_script\\SampleData\\Customer.json"

# source1 = data_clean(source_path,customer_schema,destination_path)
# print(source1.get_source_path())
# print(source1.transform(True))


BASE_DIR = Path(__file__).resolve().parent
source_path = str(BASE_DIR / "Customer.csv")
destination_path = str(BASE_DIR / "Customer.json")

source1 = data_clean(source_path, customer_schema, destination_path)
print(source1.get_source_path())
print(source1.transform(True))
