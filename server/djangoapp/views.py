# Uncomment the required imports before adding the code

# from django.shortcuts import render
# from django.http import HttpResponseRedirect, HttpResponse
# from django.contrib.auth.models import User
# from django.shortcuts import get_object_or_404, render, redirect
# from django.contrib.auth import logout
# from django.contrib import messages
# from datetime import datetime

from django.http import JsonResponse
from django.contrib.auth import login, authenticate
import logging
import json
from django.views.decorators.csrf import csrf_exempt
# from .populate import initiate


# Get an instance of a logger
logger = logging.getLogger(__name__)


# Create your views here.

# Create a `login_request` view to handle sign in request

# Create a `logout_request` view to handle sign out request
# def logout_request(request):
# ...

# Create a `registration` view to handle sign up request
# @csrf_exempt
# def registration(request):
# ...

# # Update the `get_dealerships` view to render the index page with
# a list of dealerships
# def get_dealerships(request):
# ...

# Create a `get_dealer_reviews` view to render the reviews of a dealer
# def get_dealer_reviews(request,dealer_id):
# ...

# Create a `get_dealer_details` view to render the dealer details
# def get_dealer_details(request, dealer_id):
# ...

# Create a `add_review` view to submit a review
# def add_review(request):
# ...


from django.contrib.auth.models import User
from django.contrib.auth import login, logout, authenticate
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
import logging

logger = logging.getLogger(__name__)


@csrf_exempt
def login_user(request):
    """Authenticate a registered user."""

    if request.method != "POST":
        return JsonResponse(
            {"error": "Method not allowed"},
            status=405
        )

    try:
        data = json.loads(request.body)
        username = data['userName']
        password = data['password']
    except (ValueError, KeyError, TypeError):
        return JsonResponse(
            {"error": "Invalid request"},
            status=400
        )

    user = authenticate(
        request,
        username=username,
        password=password
    )

    data = {"userName": username}

    if user is not None:
        login(request, user)

        data = {
            "userName": username,
            "status": "Authenticated"
        }

    return JsonResponse(data)


def logout_request(request):
    """Terminate the authenticated user session."""

    logout(request)

    data = {"userName": ""}

    return JsonResponse(data)


@csrf_exempt
def registration(request):
    """Register a new user and establish a session."""

    if request.method != "POST":
        return JsonResponse(
            {"error": "Method not allowed"},
            status=405
        )

    try:
        data = json.loads(request.body)

        username = data['userName']
        password = data['password']
        first_name = data['firstName']
        last_name = data['lastName']
        email = data['email']

    except (ValueError, KeyError, TypeError):
        return JsonResponse(
            {"error": "Invalid registration data"},
            status=400
        )

    if not username or not password:
        return JsonResponse(
            {"error": "Username and password are required"},
            status=400
        )

    username_exist = User.objects.filter(
        username=username
    ).exists()

    if not username_exist:

        user = User.objects.create_user(
            username=username,
            first_name=first_name,
            last_name=last_name,
            password=password,
            email=email
        )

        login(request, user)

        data = {
            "userName": username,
            "status": "Authenticated"
        }

        return JsonResponse(data)

    else:

        data = {
            "userName": username,
            "error": "Already Registered"
        }

        return JsonResponse(data)


from .models import CarMake, CarModel
from .populate import initiate
from django.http import JsonResponse


def get_cars(request):
    count = CarMake.objects.filter().count()
    print(count)

    if count == 0:
        initiate()

    car_models = CarModel.objects.select_related('car_make')

    cars = []

    for car_model in car_models:
        cars.append({
            "CarModel": car_model.name,
            "CarMake": car_model.car_make.name
        })

    return JsonResponse({"CarModels": cars})


from .restapis import get_request, analyze_review_sentiments, post_review
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from urllib.parse import quote
import json


def get_dealerships(request, state="All"):
    if state.lower() == "all":
        endpoint = "/fetchDealers"
    else:
        endpoint = "/fetchDealers/" + quote(state, safe="")

    dealerships = get_request(endpoint)

    if dealerships is None:
        return JsonResponse(
            {"status": 502, "dealers": []},
            status=502
        )

    return JsonResponse({
        "status": 200,
        "dealers": dealerships
    })


def get_dealer_details(request, dealer_id):
    dealership = get_request(
        "/fetchDealer/" + str(dealer_id)
    )

    if dealership is None:
        return JsonResponse(
            {"status": 502, "dealer": []},
            status=502
        )

    return JsonResponse({
        "status": 200,
        "dealer": dealership
    })


def get_dealer_reviews(request, dealer_id):
    reviews = get_request(
        "/fetchReviews/dealer/" + str(dealer_id)
    )

    if reviews is None:
        return JsonResponse(
            {"status": 502, "reviews": []},
            status=502
        )

    reviews.sort(
        key=lambda item: item.get("id", 0),
        reverse=True
    )

    for review in reviews:
        result = analyze_review_sentiments(
            review.get("review", "")
        )

        if isinstance(result, dict):
            review["sentiment"] = result.get(
                "sentiment", "unknown"
            )
        else:
            review["sentiment"] = "unknown"

    return JsonResponse({
        "status": 200,
        "reviews": reviews
    })


@csrf_exempt
def add_review(request):
    if not request.user.is_authenticated:
        return JsonResponse(
            {"status": 403, "error": "Authentication required"},
            status=403
        )

    if request.method != "POST":
        return JsonResponse(
            {"status": 405, "error": "POST required"},
            status=405
        )

    try:
        data = json.loads(request.body)

        if not isinstance(data, dict):
            raise ValueError("Invalid review")

        data["name"] = (
            request.user.get_full_name()
            or request.user.username
        )

        data["user_id"] = request.user.id

        if not str(data.get("review", "")).strip():
            return JsonResponse(
                {"status": 400, "error": "Review is required"},
                status=400
            )

        data["dealership"] = int(data["dealership"])

        data["car_year"] = int(data["car_year"])

    except (ValueError, TypeError, KeyError):
        return JsonResponse(
            {"status": 400, "error": "Invalid review data"},
            status=400
        )

    response = post_review(data)

    if response is None:
        return JsonResponse(
            {"status": 502, "error": "Review submission failed"},
            status=502
        )

    return JsonResponse({
        "status": 200,
        "review": response
    })
