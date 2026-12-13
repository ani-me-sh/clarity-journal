"""Fictional journal entries for the demo account. Written by Claude; no real person.

Each sample also carries the "answer key" (mood, habit statuses, positives, negatives…).
The seed uses it later to pre-fill analyses, and the benchmark compares model output against it.
"""

DEMO_EMAIL = "demo@example.com"
DEMO_PASSWORD = "demo-password-123"
DEMO_NAME = "Sam (demo)"

# Short key → habit name shown in the app.
HABITS = {
    "walk": "Morning walk",
    "read": "Read 20 minutes",
    "phone": "No phone after 10pm",
    "water": "Drink 2L water",
}

SAMPLES = [
    {
        "text": "Woke up at 6:30 and actually went for the morning walk, 25 minutes around the park before work. "
        "Work was busy: finished the login form refactor and the review went well. Drank water through the day "
        "without thinking about it. Read a few pages of my novel before bed and put the phone away at 9:45.",
        "mood": 4,
        "habits": {"walk": "kept", "read": "kept", "phone": "kept", "water": "kept"},
        "summary": "A steady, productive day. The morning walk set the tone, work went well and the evening routine held.",
        "positives": ["Morning walk before work", "Finished the login form refactor; review went well", "Phone away before 10pm"],
        "negatives": [],
        "suggested_habits": [],
        "encourage": "Every habit held today, and the walk clearly set up a calm, productive day. Keep the 6:30 start.",
    },
    {
        "text": "Slept badly and skipped the walk. Spent most of the afternoon stuck on a bug in the payment page and "
        "felt like I was getting nowhere. Ate lunch at my desk. Scrolled on my phone in bed until almost midnight, "
        "which made it worse. I did at least drink enough water.",
        "mood": 2,
        "habits": {"walk": "broken", "read": "not_mentioned", "phone": "broken", "water": "kept"},
        "summary": "A rough day: poor sleep, a frustrating bug and late-night scrolling fed each other.",
        "positives": ["Drank enough water"],
        "negatives": ["Slept badly", "Stuck on a payment page bug all afternoon", "Scrolled phone in bed until midnight"],
        "suggested_habits": ["Charge the phone outside the bedroom"],
        "encourage": "Hard days happen, and you still kept up with water. One small win tomorrow, even a short walk, can break the loop.",
    },
    {
        "text": "Normal day. Walked for 15 minutes at lunch instead of the morning. Pair-programmed with Priya and finally "
        "understood how our caching layer works. Forgot to read. Phone off by 10.",
        "mood": 3,
        "habits": {"walk": "kept", "read": "broken", "phone": "kept", "water": "not_mentioned"},
        "summary": "An ordinary, decent day with a real learning moment at work.",
        "positives": ["Walked at lunch", "Understood the caching layer while pairing with Priya", "Phone off by 10"],
        "negatives": ["Forgot to read"],
        "suggested_habits": [],
        "encourage": "Moving the walk to lunch instead of skipping it is exactly the kind of flexibility that keeps habits alive.",
    },
    {
        "text": "Saturday. Long walk by the river with my sister, then we cooked dinner together. Read for almost an hour "
        "in the afternoon. Felt rested for the first time this week. Had too much coffee and not enough water.",
        "mood": 4,
        "habits": {"walk": "kept", "read": "kept", "phone": "not_mentioned", "water": "broken"},
        "summary": "A restful Saturday with family time, a long walk and a good stretch of reading.",
        "positives": ["Long river walk with my sister", "Cooked dinner together", "Read for almost an hour", "Felt rested"],
        "negatives": ["Too much coffee, not enough water"],
        "suggested_habits": ["Swap the second coffee for a glass of water"],
        "encourage": "Time with your sister and an hour of reading: this is what rest looks like. Worth protecting.",
    },
    {
        "text": "Deadline day. Didn't walk, didn't read, barely drank water. The release went out at 7pm with one bug we "
        "had to hotfix. I'm tired and a bit annoyed that the planning was so last-minute. Phone down at 10:30.",
        "mood": 2,
        "habits": {"walk": "broken", "read": "broken", "phone": "broken", "water": "broken"},
        "summary": "A draining deadline day. The release shipped, but habits slipped and planning felt rushed.",
        "positives": ["The release went out"],
        "negatives": ["Skipped walk, reading and water on deadline day", "A hotfix was needed after release", "Last-minute planning"],
        "suggested_habits": ["Block 15 minutes for a walk even on deadline days"],
        "encourage": "You shipped under pressure. Noticing that the planning was the real problem is the useful part.",
    },
    {
        "text": "Recovery day after the release. Walked in the morning, slow and quiet. Wrote a short retro note about "
        "what went wrong with planning. Read 20 minutes. Still feel drained.",
        "mood": 3,
        "habits": {"walk": "kept", "read": "kept", "phone": "not_mentioned", "water": "not_mentioned"},
        "summary": "A quiet recovery day: habits back on track and a retro note written, though energy is still low.",
        "positives": ["Morning walk", "Wrote a retro note on the planning problems", "Read 20 minutes"],
        "negatives": ["Still feel drained"],
        "suggested_habits": [],
        "encourage": "Turning a frustrating release into a written retro is a mature move. Rest is allowed too.",
    },
    {
        "text": "Great day. Morning walk, then I gave a short demo of the new dashboard and people liked it. Lunch with "
        "friends from my old team. Drank my water, read before bed, phone in the drawer by 9:30.",
        "mood": 5,
        "habits": {"walk": "kept", "read": "kept", "phone": "kept", "water": "kept"},
        "summary": "An excellent day: a well-received demo, time with friends and every habit kept.",
        "positives": ["Dashboard demo went well", "Lunch with old teammates", "All habits kept"],
        "negatives": [],
        "suggested_habits": [],
        "encourage": "A good demo and a full set of habits. Notice how the routine and the good day go together.",
    },
    {
        "text": "Felt anxious most of the day about the performance review next week. Couldn't focus. Skipped the walk "
        "because it was raining. Read a bit to calm down, which helped. Stayed on my phone too late again.",
        "mood": 2,
        "habits": {"walk": "broken", "read": "kept", "phone": "broken", "water": "not_mentioned"},
        "summary": "Worry about next week's review crowded the day, though reading helped settle things.",
        "positives": ["Reading helped calm down"],
        "negatives": ["Anxious about next week's performance review", "Couldn't focus", "Phone too late again"],
        "suggested_habits": ["Have an indoor option for rainy days, like stretching"],
        "concerns": [{"text": "Ongoing worry about the performance review", "severity": "low"}],
        "encourage": "You found something that helps (reading) and used it. That's a skill, not luck.",
    },
    {
        "text": "Made a list of what I want to say in the review. That made it feel smaller. Walked 20 minutes. Drank "
        "water. Didn't read; watched a series instead. Phone off at 10.",
        "mood": 3,
        "habits": {"walk": "kept", "read": "broken", "phone": "kept", "water": "kept"},
        "summary": "Preparing for the review turned worry into a plan; most habits held.",
        "positives": ["Prepared notes for the review", "Walked 20 minutes", "Phone off at 10"],
        "negatives": ["Skipped reading for a series"],
        "suggested_habits": [],
        "encourage": "Writing the list was the right move: worry shrinks when it becomes a plan.",
    },
    {
        "text": "The review went better than I feared. My manager said my code reviews are really helpful. We agreed I'd "
        "lead a small project next quarter. Celebrated with a long walk. Forgot water most of the day.",
        "mood": 4,
        "habits": {"walk": "kept", "read": "not_mentioned", "phone": "not_mentioned", "water": "broken"},
        "summary": "The review went well and led to a new project to lead next quarter.",
        "positives": ["Review went well", "Will lead a small project next quarter", "Celebratory long walk"],
        "negatives": ["Forgot water most of the day"],
        "suggested_habits": [],
        "encourage": "Your preparation paid off, and now you have a project to lead. Enjoy this one.",
    },
    {
        "text": "Quiet Sunday. Cleaned the flat, did groceries, called my parents. No walk, but I was on my feet a lot. "
        "Read in the evening. Phone down at 9:50.",
        "mood": 3,
        "habits": {"walk": "broken", "read": "kept", "phone": "kept", "water": "not_mentioned"},
        "summary": "A calm, practical Sunday with a call home and an evening of reading.",
        "positives": ["Cleaned the flat and did groceries", "Called my parents", "Read in the evening"],
        "negatives": ["No walk"],
        "suggested_habits": [],
        "encourage": "Chores done and a call home: a quietly good Sunday.",
    },
    {
        "text": "Monday hit hard. Back-to-back meetings until 4pm and no time for real work. Felt like I wasted the day. "
        "Skipped my walk and ate badly. Drank water at least.",
        "mood": 2,
        "habits": {"walk": "broken", "read": "not_mentioned", "phone": "not_mentioned", "water": "kept"},
        "summary": "Meetings ate the day, leaving no time for focused work or the walk.",
        "positives": ["Kept up with water"],
        "negatives": ["Back-to-back meetings left no time for real work", "Skipped walk", "Ate badly"],
        "suggested_habits": ["Block one meeting-free focus hour each morning"],
        "encourage": "A meeting-heavy day isn't wasted if it shows you what to protect next time.",
    },
    {
        "text": "Blocked a focus hour in the morning and got the API pagination done. Walked after lunch. Read 25 "
        "minutes. Water was fine. Phone off by 10. Small things, but the day felt under control.",
        "mood": 4,
        "habits": {"walk": "kept", "read": "kept", "phone": "kept", "water": "kept"},
        "summary": "A focus hour paid off and every habit held; the day felt under control.",
        "positives": ["Focus hour worked: pagination done", "Walk after lunch", "All habits kept"],
        "negatives": [],
        "suggested_habits": [],
        "encourage": "You tried the focus hour and it worked on day one. That's a keeper.",
    },
    {
        "text": "Okay day. Helped a new teammate set up their laptop, which took longer than expected. Walked in the "
        "morning. Phone in bed until 11, that keeps happening on weeknights. Tired.",
        "mood": 3,
        "habits": {"walk": "kept", "read": "not_mentioned", "phone": "broken", "water": "not_mentioned"},
        "summary": "A helpful but tiring day; late phone use on weeknights keeps coming back.",
        "positives": ["Helped a new teammate get set up", "Morning walk"],
        "negatives": ["Phone in bed until 11 again", "Tired"],
        "suggested_habits": ["Charge the phone outside the bedroom on weeknights"],
        "encourage": "Helping a new teammate is generous work. The walk held, too.",
    },
]

# Days (counting back from yesterday) with no entry, so the calendar and streaks have gaps.
GAP_DAYS = {5, 12, 13, 21}
DAYS_BACK = 29
