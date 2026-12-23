"""Part 2 (first checks): missing values and duplicate rows."""


def check_quality(df):
    issues = []
    for column in df.columns:
        blank = df[column].isna()      # True where a value is empty
        if blank.any():
            rows = [int(i) + 2 for i in df.index[blank]]
            issues.append({"column": column, "check": "missing_value",
                           "count": len(rows), "rows": rows[:5]})

    repeated = df.duplicated()         # True for a repeat of an earlier row
    if repeated.any():
        rows = [int(i) + 2 for i in df.index[repeated]]
        issues.append({"column": "(whole row)", "check": "duplicate_row",
                       "count": len(rows), "rows": rows[:5]})
    return issues
