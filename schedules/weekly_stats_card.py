from managed_deepagents import define_schedule


schedule = define_schedule(
    cron="30 20 * * 1",
    timezone="Europe/Prague",
    context={"weekly_stats_card": True},
    prompt=(
        "Make this week's stats card. Call get_weekly_metrics, pick the two most "
        "interesting numbers, and make a social-card named weekly-stats. Show the "
        "change from last week."
    ),
)
