import pickle
import pandas as pd
import numpy as np

with open("final_model.pkl", "rb") as f:
    model = pickle.load(f)

REAL_INPUT = {
    "bio_length": 145,
    "has_bio": 1,
    "posts_count": 210,
    "followers_following_ratio": 1.8,
    "username": "rohit_travels",
    "bio_keywords_score": 0.85,
    "followers_count": 4200,
    "account_age_days": 1460,
    "bio_text": "Travel blogger",
    "following_count": 2300,
    "posts_per_week": 3,
    "has_profile_picture": 1,
    "is_private": 0,
    "username_suspicious": 0
}

FAKE_INPUT = {
    "bio_length": 12,
    "has_bio": 1,
    "posts_count": 3,
    "followers_following_ratio": 0.02,
    "username": "free_cash_938472",
    "bio_keywords_score": 0.15,
    "followers_count": 40,
    "account_age_days": 25,
    "bio_text": "Win money",
    "following_count": 1900,
    "posts_per_week": 0,
    "has_profile_picture": 0,
    "is_private": 0,
    "username_suspicious": 1
}

X_real = pd.DataFrame([REAL_INPUT])
X_fake = pd.DataFrame([FAKE_INPUT])

pred_real = model.predict(X_real)[0]
pred_fake = model.predict(X_fake)[0]

print("REAL:", "fake" if int(pred_real) == 1 else "real")
print("FAKE:", "fake" if int(pred_fake) == 1 else "real")
