import csv
import os
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

CSV_FILE = "study_log.csv"
DAYS = {1: "Mon", 2: "Tue", 3: "Wed", 4: "Thu", 5: "Fri", 6: "Sat", 7: "Sun"}
SAMPLES = [
    [1, "Python", 45], [1, "Math", 30], [2, "Physics", 50], [2, "Python", 40],
    [3, "Math", 60], [4, "Python", 55], [4, "Physics", 35], [5, "Math", 45],
    [6, "Python", 75], [6, "Physics", 40], [7, "Math", 50], [7, "Python", 30],
]


class StudySession:
    def __init__(self, day: int, subject: str, minutes: int):
        if not (1 <= day <= 7):
            raise ValueError("Day must be between 1 and 7.")
        if not subject.strip():
            raise ValueError("Subject cannot be empty.")
        if minutes <= 0:
            raise ValueError("Minutes must be a positive whole number.")
        self.day, self.subject, self.minutes = day, subject.strip(), minutes

    def to_row(self):
        return [self.day, self.subject, self.minutes]


def init_csv():
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["day", "subject", "minutes"])
            w.writerows(SAMPLES)


def add_session():
    try:
        day = int(input("Day (1=Mon..7=Sun): ").strip())
        subject = input("Subject: ").strip()
        minutes = int(input("Minutes: ").strip())
        s = StudySession(day, subject, minutes)
        with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(s.to_row())
        print("[Saved] Study session added.")
    except ValueError as e:
        print(f"[Error] {e}")


def view_sessions():
    try:
        with open(CSV_FILE, "r", encoding="utf-8") as f:
            for i, row in enumerate(csv.DictReader(f), 1):
                d = int(row["day"])
                print(f"{i}. {d} ({DAYS.get(d, '')}) | {row['subject']} | {row['minutes']} min")
    except FileNotFoundError:
        print("[Error] study_log.csv not found.")


def load_df():
    df = pd.read_csv(CSV_FILE)
    df["day"] = pd.to_numeric(df["day"], errors="coerce")
    df["minutes"] = pd.to_numeric(df["minutes"], errors="coerce")
    df = df.dropna().astype({"day": int, "minutes": int})
    return df[(df["day"].between(1, 7)) & (df["minutes"] > 0)]


def show_summary():
    try:
        df = load_df()
        arr = df["minutes"].to_numpy()
        print(f"Total: {np.sum(arr)} min | Avg: {np.mean(arr):.1f} min | Longest: {np.max(arr)} min")
        print("\nBy Subject:\n", df.groupby("subject")["minutes"].sum().to_string())
        day_sum = df.groupby("day")["minutes"].sum().sort_index()
        day_sum.index = [f"{d} ({DAYS[d]})" for d in day_sum.index]
        print("\nBy Day:\n", day_sum.to_string())
    except FileNotFoundError:
        print("[Error] study_log.csv not found.")


def show_charts():
    try:
        df = load_df()
        subj = df.groupby("subject")["minutes"].sum().sort_values(ascending=False)
        plt.figure(figsize=(7, 4))
        plt.bar(subj.index, subj.values)
        plt.title("Total Study Minutes by Subject")
        plt.xlabel("Subject")
        plt.ylabel("Minutes")
        plt.tight_layout()
        plt.savefig("minutes_by_subject.png")
        plt.close()

        days = df.groupby("day")["minutes"].sum().sort_index()
        plt.figure(figsize=(7, 4))
        plt.plot([f"{d} ({DAYS[d]})" for d in days.index], days.values, marker="o")
        plt.title("Total Study Minutes by Day")
        plt.xlabel("Day")
        plt.ylabel("Minutes")
        plt.tight_layout()
        plt.savefig("minutes_by_day.png")
        plt.close()
        print("[Saved] minutes_by_subject.png and minutes_by_day.png generated.")
    except FileNotFoundError:
        print("[Error] study_log.csv not found.")


def main():
    init_csv()
    while True:
        print("\n1.Add  2.View  3.Summary  4.Charts  5.Exit")
        ch = input("Option: ").strip()
        if ch == "1":
            add_session()
        elif ch == "2":
            view_sessions()
        elif ch == "3":
            show_summary()
        elif ch == "4":
            show_charts()
        elif ch == "5":
            break
        else:
            print("[Invalid] Choose an option between 1 and 5.")


if __name__ == "__main__":
    main()
