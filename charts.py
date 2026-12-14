import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as dates
from loader import SUBJECTS, HOURS

navy, teal, gold = "#173451", "#08887f", "#e49732"
plt.rcParams.update(
    {
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.edgecolor": "#ccd7df",
        "text.color": navy,
        "axes.labelcolor": navy,
        "axes.titleweight": "bold",
        "axes.titlepad": 14,
        "font.size": 10,
    }
)


def dashboard(students):
    fig, axes = plt.subplots(2, 3, figsize=(16, 9))
    fig.subplots_adjust(
        left=0.065, right=0.975, bottom=0.09, top=0.81, wspace=0.32, hspace=0.45
    )
    fig.text(0.055, 0.92, "Student performance", fontsize=25, weight="bold")
    fig.text(
        0.055,
        0.875,
        f"{len(students)} students    /    Mean {students.Average.mean():.2f}    /    {students.At_Risk.sum()} flagged for support",
        fontsize=13,
        color=teal,
    )
    bar, hist, scatter, box, pie, line = axes.flat
    for ax, title in zip(
        axes.flat,
        [
            "Mean score by department",
            "Distribution of student averages",
            "Study time and performance",
            "Subject scores",
            "Grade distribution",
            "Mean score by exam date",
        ],
    ):
        ax.set_title(title, loc="left", fontsize=13)
        if ax != pie:
            ax.set_axisbelow(True)
            ax.grid(axis="y", color="#e5edf1")
    dep = students.groupby("Department").Average.mean().sort_values()
    bars = bar.barh(dep.index, dep, color=[navy] * 4 + [teal])
    bar.bar_label(bars, fmt="%.2f", padding=4)
    bar.set_xlim(0, 75)
    hist.hist(students.Average, bins=range(25, 96, 5), color=teal, edgecolor="white")
    hist.set(xlabel="Average mark", ylabel="Students")
    scatter.scatter(students[HOURS], students.Average, s=18, alpha=0.45, color=teal)
    scatter.set(xlabel="Hours per week", ylabel="Average mark")
    box.boxplot(
        students[list(SUBJECTS)].values,
        patch_artist=True,
        boxprops=dict(facecolor="#a9dfd9"),
        medianprops=dict(color=navy),
    )
    box.set_xticks(range(1, 6), SUBJECTS)
    grades = students.Grade.value_counts().sort_index()
    wedges, _ = pie.pie(
        grades,
        startangle=90,
        colors=[gold, "#68c3b8", teal, navy, "#7196be", "#cb5762"],
        wedgeprops=dict(width=0.48, edgecolor="white"),
    )
    pie.legend(
        wedges,
        [f"{k}    {v}  ({v/len(students):.1%})" for k, v in grades.items()],
        loc="center left",
        bbox_to_anchor=(0.86, 0.5),
        frameon=False,
    )
    daily = students.groupby("Exam_Date").Average.mean()
    line.plot(daily.index, daily, marker="o", color=teal)
    line.xaxis.set_major_formatter(dates.DateFormatter("%d %b"))
    line.set_xticks(daily.index[::2])
    line.set_ylabel("Average mark")
    fig.savefig("dashboard.png", dpi=160)
    plt.close(fig)
