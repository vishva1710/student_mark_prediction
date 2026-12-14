import pandas as pd

SUBJECTS = ("Math", "Python", "Statistics", "DBMS", "English")
HOURS = "Study_Hours_Per_Week"
ATT = "Attendance_Pct"
NUM = [ATT, HOURS, *SUBJECTS]


def read(path, students=False):
    try:
        df = pd.read_csv(path, keep_default_na=False, na_values=[""])
        if students:
            df[NUM] = df[NUM].apply(pd.to_numeric, errors="raise")
            df["Exam_Date"] = pd.to_datetime(df.Exam_Date, format="%d-%m-%Y")
            if df.Exam_Date.isna().any():
                raise ValueError("Missing exam date")
    except FileNotFoundError:
        print("Missing file:", path)
        raise
    except (ValueError, KeyError) as error:
        print("Invalid data:", error)
        raise
    else:
        return df
    finally:
        print("Finished reading", path)


def fences(series):
    low, high = series.quantile([0.25, 0.75])
    margin = 1.5 * (high - low)
    return low - margin, high + margin


def clean(raw, departments):
    df = raw.drop_duplicates().copy()
    if not df.Student_ID.is_unique:
        raise ValueError("Conflicting IDs")
    df["Name"] = df.Name.str.strip().str.title()
    df["Gender"] = df.Gender.str.strip().str.title().fillna("Unknown")
    df["Parental_Education"] = df.Parental_Education.fillna("Unknown")
    audit = {}
    for col in NUM:
        s = df[col]
        lo, hi = fences(s)
        flags = s.notna() & ~s.between(lo, hi)
        audit[col] = dict(lower=lo, upper=hi, ids=df.loc[flags, "Student_ID"].tolist())
        if col == HOURS:
            s = s.mask(s < 0).clip(upper=hi)
        elif not s.dropna().between(0, 100).all():
            raise ValueError("Outside 0-100: " + col)
        df[col] = s.fillna(s.median())
    df = df.merge(departments, on="Department", how="left", validate="many_to_one")
    if df.isna().any().any():
        raise ValueError("Unresolved missing data or department")
    return df, audit
