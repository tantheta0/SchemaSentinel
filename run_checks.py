from schema import load_csv, learn_schema, validate
from quality import check_quality

schema = learn_schema(load_csv("baseline.csv"))
new = load_csv("new.csv")

# Blanks are reported by check_quality, so skip them here
part1 = [i for i in validate(new, schema) if i["check"] != "not_nullable"]
for issue in part1 + check_quality(new):
    print(issue)
