import os

# Tests read backend/.env like the app, but never touch your dev database.
os.environ["MONGODB_DB"] = "clarity_test"
