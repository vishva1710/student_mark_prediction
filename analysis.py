import numpy as np
from loader import SUBJECTS, HOURS, ATT


def calculate_grade(marks, pass_mark=40):
    if marks < pass_mark:
        return "F"
    for cutoff, grade in [(90, "A+"), (80, "A"), (70, "B"), (60, "C"), (50, "D")]:
        if marks >= cutoff:
            return grade
    return "E"


def average(*marks):
    if not marks:
        raise ValueError("Provide at least one mark")
    return sum(marks) / len(marks)


class Student:
    def __init__(self, name, marks):
        self.name = name
        self._marks = tuple(marks)

    def get_remark(self):
        return "Passed" if average(*self._marks) >= 40 else "Below pass mark"


class TopperStudent(Student):
    def get_remark(self):
        return "Top ten"


def analyze(df):
    marks = df[list(SUBJECTS)].to_numpy(float)
    print(
        "Shape, dimensions",
        marks.shape,
        marks.ndim,
        "Reshaped",
        marks.reshape(-1, 1).shape,
    )
    for axis in (0, 1):
        for fn in (np.mean, np.max, np.min):
            print(fn.__name__, axis, fn(marks, axis=axis)[:5])
    # Grace marks are only a NumPy exercise. Keep the original results.
    grace = np.minimum(marks + 5, 100)
    print("Grace exercise only", grace[:5])
    df["Total"] = marks.sum(axis=1)
    df["Average"] = marks.mean(axis=1)
    df["Grade"] = df.Average.map(lambda x: calculate_grade(x, pass_mark=40))
    df["Result"] = np.where(df.Grade == "F", "Fail", "Pass")
    df["At_Risk"] = (df.Average < 40) | (df[ATT] < 65)
    df.sort_values(["Total", "Student_ID"], ascending=[False, True], inplace=True)
    show_examples(df)
    return statistics(df)


def show_examples(df):
    sample = df.head(5).to_dict("records")
    names = [row["Name"].strip().title().split()[0][:4] for row in sample]
    high = [row[col] for row in sample for col in SUBJECTS if row[col] > 75]
    departments = {name for name in df.Department}
    totals = {row.Student_ID: row.Total for row in df.itertuples()}
    print("First four letters:", names)
    print("Marks above 75:", high)
    print("Departments:", sorted(departments))
    print("First student's total:", totals[sample[0]["Student_ID"]])
    averages = map(lambda row: row["Average"], sample)
    print("Averages above 75:", list(filter(lambda mark: mark > 75, averages)))


def statistics(df):
    scores = df[[HOURS, ATT, "Average"]]
    s = df.Average
    result = dict(
        mean=s.mean(),
        median=s.median(),
        mode=s.mode().tolist(),
        variance=s.var(),
        std=s.std(),
        percentiles=s.quantile([0.25, 0.5, 0.75, 0.9]).to_dict(),
        correlation=scores.corr().to_dict(),
        covariance=scores.cov().to_dict(),
        subjects=df[list(SUBJECTS)].mean().to_dict(),
        grades=df.Grade.value_counts().to_dict(),
        at_risk=int(df.At_Risk.sum()),
        results=df.Result.value_counts().to_dict(),
    )
    for col in ["Department", "Section", "Gender", "Internet_Access"]:
        result[col] = df.groupby(col).Average.agg(["size", "mean"]).to_dict("index")
    return result
