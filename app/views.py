from django.shortcuts import render
from app.models import AdminMaster
from app.models import Register
import sys
import pickle
from django.http import HttpResponse
import pandas as pd
from django.http import JsonResponse
import joblib

import os
from django.conf import settings
import numpy as np
from app.models import PredictHistory
from django.db.models import Count
from django.utils.timezone import now, timedelta
from django.db.models.functions import TruncDate


def openLogin(request):
    return render(request, "admin/admin_login.html", {})

def webIndex(request):
    web_email = request.session.get("web_email")
    return render(request, "web/index.html", {"web_email": web_email})

def about(request):
    web_email = request.session.get("web_email")
    return render(request, "web/about.html", {"web_email": web_email})

def contact(request):
    web_email = request.session.get("web_email")
    return render(request, "web/contact.html", {"web_email": web_email})

def loginUser(request):
    return render(request, "web/login.html", {})

def loginAdmin(request):
    return render(request, "web/adminLogin.html", {})

def register(request):
    return render(request, "web/register.html", {})

def profile(request):
    history = PredictHistory.objects.filter(
        ph_created_by=request.session.get("web_email")
    )

    real_count = history.filter(prediction="REAL").count()
    fake_count = history.filter(prediction="FAKE").count()

    return render(request, "web/profile.html", {
        "history": history.order_by("-created_at"),
        "real_count": real_count,
        "fake_count": fake_count
    })

def webLogin(request):
    if request.method != "POST":
        return HttpResponse("0")

    email = request.POST.get("txtEmail")
    password = request.POST.get("txtPassword")

    user = Register.objects.filter(
        rg_email=email,
        rg_password=password
    ).first()

    if user:
        request.session["web_email"] = user.rg_email
        request.session["web_user_id"] = user.rg_id
        return HttpResponse("USER")

    return HttpResponse("0")


def adminLogin(request):
    if request.method != "POST":
        return HttpResponse("0")

    email = request.POST.get("txtEmail")
    password = request.POST.get("txtPassword")

    admin = AdminMaster.objects.filter(
        ad_email=email,
        ad_password=password,
        ad_status="0"
    ).first()

    if admin:
        request.session["admin_id"] = admin.ad_id
        request.session["admin_email"] = admin.ad_email
        request.session["admin_role"] = admin.ad_role
        return HttpResponse("ADMIN")

    return HttpResponse("0")


def webLogout(request):
    del request.session["web_email"]
    return render(request, "web/index.html")

def newRegister(request):
    if Register.objects.filter(
        rg_email=request.POST["txtEmail"], rg_mobile=request.POST["txtMobileNo"]
    ).count():
        return HttpResponse("10")
    else:
        lclID = Register.objects.count()
        status = "0"
        lclNewID = lclID + 1

        Register.objects.create(
            rg_id=lclNewID,
            rg_name=request.POST["txtName"],
            rg_mobile=request.POST["txtMobileNo"],
            rg_email=request.POST["txtEmail"],
            rg_password=request.POST["txtPassword"],
        )

        return HttpResponse("0")

def saveContact(request):
    lclID = Contact.objects.count()
    status = "0"
    lclNewID = lclID + 1

    Contact.objects.create(
        co_id=lclNewID,
        co_name=request.POST["txtName"],
        co_email=request.POST["txtEmail"],
        co_mobile=request.POST["txtMobileNo"],
        co_subject=request.POST["txtSubject"],
        co_message=request.POST["txtMessage"],
        co_status=status,
    )

    return HttpResponse()

# 1 is FAKE
# 0 is REAL
MODEL_PATH = os.path.join(settings.BASE_DIR, "static", "final_model.pkl")

try:
    with open(MODEL_PATH, "rb") as f:
        final_model = pickle.load(f)
    final_model_error = None
except Exception as e:
    final_model = None
    final_model_error = str(e)


def predictData(request):
    if request.method != "POST":
        return JsonResponse({"error": "Invalid request"}, status=400)

    if final_model is None:
        return JsonResponse({"error": final_model_error}, status=500)

    try:
        d = request.POST
        new_data = pd.DataFrame([{
            "username": d.get("username", ""),
            "bio_text": d.get("bio_text", ""),
            "bio_length": float(d.get("bio_length", 0)),
            "has_bio": int(d.get("has_bio", 0)),
            "posts_count": float(d.get("posts_count", 0)),
            "posts_per_week": float(d.get("posts_per_week", 0)),
            "followers_count": float(d.get("followers_count", 0)),
            "following_count": float(d.get("following_count", 0)),
            "followers_following_ratio": float(d.get("followers_following_ratio", 0)),
            "bio_keywords_score": float(d.get("bio_keywords_score", 0)),
            "account_age_days": float(d.get("account_age_days", 0)),
            "has_profile_picture": int(d.get("has_profile_picture", 0)),
            "is_private": int(d.get("is_private", 0)),
            "username_suspicious": int(d.get("username_suspicious", 0)),
        }])
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)

    # -----------------------------
    # Prediction
    # -----------------------------
    raw_pred = int(final_model.predict(new_data)[0])
    proba = final_model.predict_proba(new_data)[0]

    fake_prob = round(proba[1] * 100, 2)
    real_prob = round(proba[0] * 100, 2)

    prediction = "FAKE" if raw_pred == 1 else "REAL"
    data = request.POST

    # -----------------------------
    # Reason Generation
    # -----------------------------
    reasons = []

    if int(data.get("has_profile_picture", 0)) == 0:
        reasons.append("No profile picture")

    followers = float(data.get("followers_count", 0))
    following = float(data.get("following_count", 0))
    if following > 0 and (followers / following) < 0.3:
        reasons.append("Followers/Following ratio suspicious")

    if float(data.get("posts_count", 0)) < 5:
        reasons.append("Very low number of posts")

    if int(data.get("has_bio", 0)) == 0 or float(data.get("bio_length", 0)) < 10:
        reasons.append("Bio missing or incomplete")

    if float(data.get("account_age_days", 0)) < 30:
        reasons.append("Account recently created")

    if not reasons:
        reasons.append("Profile behavior looks normal")

    reason_text = ", ".join(reasons)

    # -----------------------------
    # Save to DB (WITH reason_text)
    # -----------------------------
    PredictHistory.objects.create(
        username=data.get("username"),
        bio_text=data.get("bio_text"),
        bio_length=float(data.get("bio_length")),
        has_bio=int(data.get("has_bio")),
        posts_count=float(data.get("posts_count")),
        posts_per_week=float(data.get("posts_per_week")),
        followers_count=float(data.get("followers_count")),
        following_count=float(data.get("following_count")),
        followers_following_ratio=float(data.get("followers_following_ratio")),
        bio_keywords_score=float(data.get("bio_keywords_score")),
        account_age_days=float(data.get("account_age_days")),
        has_profile_picture=int(data.get("has_profile_picture")),
        is_private=int(data.get("is_private")),
        username_suspicious=int(data.get("username_suspicious")),
        prediction=prediction,
        fake_confidence=fake_prob,
        real_confidence=real_prob,
        reason_text=reason_text,
        ph_created_by=request.session["web_email"]
    )

    # -----------------------------
    # API Response
    # -----------------------------
    return JsonResponse({
        "raw_prediction": raw_pred,
        "prediction": prediction,
        "confidence": {
            "fake": f"{fake_prob}%",
            "real": f"{real_prob}%"
        }
    })


def clean_csv_dataframe(df):

    text_cols = ["username", "bio_text"]
    for col in text_cols:
        df[col] = df[col].fillna("").astype(str)

    numeric_cols = [
        "bio_length", "has_bio", "posts_count", "posts_per_week",
        "followers_count", "following_count",
        "followers_following_ratio", "bio_keywords_score",
        "account_age_days", "has_profile_picture",
        "is_private", "username_suspicious"
    ]

    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    return df

def predictCSV(request):

    if request.method != "POST":
        return JsonResponse({"error": "Invalid request"}, status=400)

    if final_model is None:
        return JsonResponse({"error": final_model_error}, status=500)

    if "csv_file" not in request.FILES:
        return JsonResponse({"error": "CSV file missing"}, status=400)

    df = pd.read_csv(request.FILES["csv_file"])

    required_cols = [
        "username","bio_text","bio_length","has_bio","posts_count",
        "posts_per_week","followers_count","following_count",
        "followers_following_ratio","bio_keywords_score",
        "account_age_days","has_profile_picture",
        "is_private","username_suspicious"
    ]

    for col in required_cols:
        if col not in df.columns:
            return JsonResponse({"error": f"Missing column: {col}"}, status=400)

    df = clean_csv_dataframe(df)

    results = []

    for i in range(len(df)):

        row_df = df.iloc[[i]]

        raw_pred = int(final_model.predict(row_df)[0])
        proba = final_model.predict_proba(row_df)[0]

        fake_prob = round(proba[1] * 100, 2)
        real_prob = round(proba[0] * 100, 2)

        prediction = "FAKE" if raw_pred == 1 else "REAL"

        row = df.iloc[i]

        # -----------------------------
        # Reason Generation Logic
        # -----------------------------
        reasons = []

        if row["has_profile_picture"] == 0:
            reasons.append("No profile picture")

        if row["following_count"] > 0 and (row["followers_count"] / row["following_count"]) < 0.3:
            reasons.append("Followers/Following ratio suspicious")

        if row["posts_count"] < 5:
            reasons.append("Very low number of posts")

        if row["has_bio"] == 0 or row["bio_length"] < 10:
            reasons.append("Bio missing or incomplete")

        if row["account_age_days"] < 30:
            reasons.append("Account recently created")

        if not reasons:
            reasons.append("Profile behavior looks normal")

        reason_text = ", ".join(reasons)

        # -----------------------------
        # Save to History
        # -----------------------------
        PredictHistory.objects.create(
            username=row["username"],
            bio_text=row["bio_text"],
            bio_length=row["bio_length"],
            has_bio=row["has_bio"],
            posts_count=row["posts_count"],
            posts_per_week=row["posts_per_week"],
            followers_count=row["followers_count"],
            following_count=row["following_count"],
            followers_following_ratio=row["followers_following_ratio"],
            bio_keywords_score=row["bio_keywords_score"],
            account_age_days=row["account_age_days"],
            has_profile_picture=row["has_profile_picture"],
            is_private=row["is_private"],
            username_suspicious=row["username_suspicious"],
            prediction=prediction,
            fake_confidence=fake_prob,
            real_confidence=real_prob,
            reason_text=reason_text,
            ph_created_by=request.session.get("web_email")
        )

        # -----------------------------
        # API Response
        # -----------------------------
        results.append({
            "username": row["username"],
            "prediction": prediction,
            "fake_confidence": f"{fake_prob}%",
            "real_confidence": f"{real_prob}%",
            "reasons": reason_text
        })

    return JsonResponse({"results": results})



def admin_dashboard(request):
    if "admin_id" not in request.session:
        return redirect("/login/")

    total_users = Register.objects.count()
    total_predictions = PredictHistory.objects.count()

    real_count = PredictHistory.objects.filter(prediction="REAL").count()
    fake_count = PredictHistory.objects.filter(prediction="FAKE").count()

    recent_predictions = PredictHistory.objects.order_by("-created_at")[:50]

    last_7_days = (
        PredictHistory.objects
        .filter(created_at__gte=now() - timedelta(days=7))
        .annotate(day=TruncDate("created_at"))
        .values("day")
        .annotate(count=Count("ph_id"))
        .order_by("day")
    )

    fake_no_dp = PredictHistory.objects.filter(
        prediction="FAKE", has_profile_picture=0
    ).count()

    fake_new_accounts = PredictHistory.objects.filter(
        prediction="FAKE", account_age_days__lt=30
    ).count()

    top_users = (
        PredictHistory.objects
        .values("ph_created_by")
        .annotate(total=Count("ph_id"))
        .order_by("-total")[:5]
    )

    return render(request, "admin/admin_dashboard.html", {
        "total_users": total_users,
        "total_predictions": total_predictions,
        "real_count": real_count,
        "fake_count": fake_count,
        "recent_predictions": recent_predictions,
        "last_7_days": list(last_7_days),
        "fake_no_dp": fake_no_dp,
        "fake_new_accounts": fake_new_accounts,
        "top_users": top_users
    })