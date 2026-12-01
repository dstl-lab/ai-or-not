"""First-look summary of the study data.

    uv run --group analysis python -m analysis.summary [--practice]
"""

import argparse

import pandas as pd

from analysis.load import load


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--practice", action="store_true", help="include practice sessions")
    args = parser.parse_args()

    data = load(include_practice=args.practice)
    wide = data["responses_wide"]
    done = wide[wide["completed_at"].astype(bool)].copy()
    sessions = data["sessions"]
    print(f"Participants: {sessions['participant_id'].nunique()}  "
          f"(finished sessions: {sessions['finished_at'].astype(bool).sum()})")
    print(f"Completed site judgments: {len(done)}\n")
    if done.empty:
        print("No completed judgments yet.")
        return

    done["n_marks"] = pd.to_numeric(done["ai_marks__count"], errors="coerce")
    per_site = done.groupby(["site_position", "site_title"]).agg(
        n=("participant_id", "count"),
        ai_look=("ai_look_overall", "mean"),
        ai_use=("ai_use_est", "mean"),
        spots_marked=("n_marks", "mean"),
        message=("story_message", "mean"),
        flow=("story_flow", "mean"),
        intent=("story_intent", "mean"),
        effort=("effort_est", "mean"),
        confidence=("confidence", "mean"),
        quality=("quality", "mean"),
        minutes=("seconds_on_site", lambda s: s.mean() / 60),
    ).round(2)
    with pd.option_context("display.width", 160, "display.max_colwidth", 40):
        print("Per website (means; ai_look and ai_use are 0-5, the rest 1-5):")
        print(per_site.to_string(), "\n")

    marks = data["marks"]
    if not marks.empty:
        print("What kind of element participants marked:")
        print(marks["kind"].value_counts().to_string(), "\n")

    r = done["ai_look_overall"].corr(done["ai_use_est"])
    print(f"Correlation between first-glance AI look and estimated AI use: r = {r:.2f}")
    r = done["ai_use_est"].corr(done["quality"])
    print(f"Correlation between estimated AI use and quality: r = {r:.2f}")


if __name__ == "__main__":
    main()
