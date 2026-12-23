"""Part 1: learn a schema from historical data and validate new data against it."""
import pandas as pd

BOOLS = {"true", "false", "yes", "no"}
MATCH = 0.9  # share of values that must fit for a column to get that type


def load_csv(path):
    # Read everything as text so that wrong values are not silently converted
    df = pd.read_csv(path, dtype=str)
    return df.apply(lambda s: s.str.strip())


def fits(values, kind):
    """True/False per value: does it match the type?"""
    if kind in ("integer", "float"):
        num = pd.to_numeric(values, errors="coerce")
        return num.notna() if kind == "float" else num.notna() & (num % 1 == 0)
    if kind == "boolean":
        return values.str.lower().isin(BOOLS)
    if kind == "date":
        return pd.to_datetime(values, errors="coerce", format="mixed").notna()
    return values.notna()


def infer_type(series):
    values = series.dropna()
    for kind in ("boolean", "integer", "float", "date"):
        if len(values) and fits(values, kind).mean() >= MATCH:
            return kind
    return "text"


def learn_schema(df):
    """Return a JSON-friendly description of what good data looks like."""
    schema = {}
    for name in df.columns:
        col = df[name]
        rule = {"type": infer_type(col), "nullable": bool(col.isna().any())}
        values = col.dropna()
        # Few repeating text values means the column is a category
        if rule["type"] == "text" and values.nunique() <= min(20, len(values) / 2):
            rule["allowed"] = sorted(values.unique().tolist())
        schema[name] = rule
    return schema


def validate(df, schema):
    """Compare new data with the learned schema. Returns a list of issues."""
    import pandera.pandas as pa

    columns = {}
    for name, rule in schema.items():
        checks = [pa.Check(lambda s, k=rule["type"]: fits(s, k), name=f"type_{rule['type']}")]
        if "allowed" in rule:
            checks.append(pa.Check(lambda s, a=rule["allowed"]: s.isin(a), name="unknown_category"))
        columns[name] = pa.Column(checks=checks, nullable=rule["nullable"], required=True)

    issues = [{"column": c, "check": "unexpected_column", "count": 1, "rows": []}
              for c in df.columns if c not in schema]
    issues += [{"column": c, "check": "missing_column", "count": 1, "rows": []}
               for c in schema if c not in df.columns]

    present = {c: rule for c, rule in columns.items() if c in df.columns}
    try:
        pa.DataFrameSchema(present).validate(df, lazy=True)  # lazy = collect all errors
    except pa.errors.SchemaErrors as error:
        for (column, check), group in error.failure_cases.groupby(["column", "check"]):
            rows = [int(i) + 2 for i in group["index"].dropna()]  # line number in the CSV
            issues.append({"column": column, "check": check, "count": len(group), "rows": rows[:5]})
    return issues
