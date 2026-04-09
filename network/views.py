from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.http import JsonResponse
from django.shortcuts import HttpResponseRedirect, render
from django.urls import reverse
from django.core.paginator import Paginator
from django.views.decorators.csrf import csrf_exempt
import json

from .models import User, Post


def index(request):
    return render(request, "network/index.html")


def posts(request, username=None):
    if username:
        try:
            user = User.objects.get(username=username)
            all_posts = Post.objects.filter(user=user).order_by("-timestamp")
        except:
            return JsonResponse({"error": "User not found"}, status=404)
    else:
        all_posts = Post.objects.all().order_by("-timestamp")
    
    paginator = Paginator(all_posts, 10)
    page_num = request.GET.get("page", 1)
    posts_page = paginator.get_page(page_num)
    
    posts_list = []
    for post in posts_page:
        post_data = post.serialized()
        if request.user.is_authenticated:
            if request.user in post.likes.all():
                post_data["liked_by_user"] = True
        posts_list.append(post_data)
    
    return JsonResponse({
        "posts": posts_list,
        "has_next": posts_page.has_next(),
        "has_previous": posts_page.has_previous(),
        "page": posts_page.number,
        "total_pages": paginator.num_pages
    })


@login_required
def create_post(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST request required"}, status=400)
    
    data = json.loads(request.body)
    content = data.get("content", "")
    
    if not content:
        return JsonResponse({"error": "Content cannot be empty"}, status=400)
    
    post = Post(user=request.user, content=content)
    post.save()
    
    return JsonResponse({"message": "Post created", "id": post.id}, status=201)


@login_required
def edit_post(request, post_id):
    try:
        post = Post.objects.get(id=post_id)
    except:
        return JsonResponse({"error": "Post not found"}, status=404)
    
    if post.user != request.user:
        return JsonResponse({"error": "You can only edit your own posts"}, status=403)
    
    if request.method == "PUT":
        data = json.loads(request.body)
        new_content = data.get("content", "")
        
        if not new_content:
            return JsonResponse({"error": "Content cannot be empty"}, status=400)
        
        post.content = new_content
        post.save()
        return JsonResponse({"message": "Post updated"})
    
    return JsonResponse({"error": "PUT request required"}, status=400)


@login_required
def like_post(request, post_id):
    try:
        post = Post.objects.get(id=post_id)
    except:
        return JsonResponse({"error": "Post not found"}, status=404)
    
    if request.method == "PUT":
        data = json.loads(request.body)
        like = data.get("like", True)
        
        if like:
            post.likes.add(request.user)
        else:
            post.likes.remove(request.user)
        
        post.save()
        return JsonResponse({"likes": post.like_count()})
    
    return JsonResponse({"error": "PUT request required"}, status=400)


@login_required
def follow_toggle(request, username):
    try:
        user_to_follow = User.objects.get(username=username)
    except:
        return JsonResponse({"error": "User not found"}, status=404)
    
    if user_to_follow == request.user:
        return JsonResponse({"error": "You cannot follow yourself"}, status=400)
    
    if request.method == "PUT":
        data = json.loads(request.body)
        follow = data.get("follow", True)
        
        if follow:
            request.user.followers.add(user_to_follow)
        else:
            request.user.followers.remove(user_to_follow)
        
        return JsonResponse({
            "followers_count": user_to_follow.followers.count(),
            "following_count": user_to_follow.following.count()
        })
    
    return JsonResponse({"error": "PUT request required"}, status=400)


def profile(request, username):
    try:
        user_profile = User.objects.get(username=username)
    except:
        return render(request, "network/error.html", {"message": "User not found"})
    
    return render(request, "network/profile.html", {
        "profile_user": user_profile
    })


@login_required
def following_page(request):
    return render(request, "network/following.html")


@csrf_exempt
@login_required
def following_posts_json(request):
    following_users = request.user.followers.all()
    all_posts = Post.objects.filter(user__in=following_users).order_by("-timestamp")
    
    paginator = Paginator(all_posts, 10)
    page_num = request.GET.get("page", 1)
    posts_page = paginator.get_page(page_num)
    
    posts_list = []
    for post in posts_page:
        post_data = post.serialized()
        if request.user in post.likes.all():
            post_data["liked_by_user"] = True
        posts_list.append(post_data)
    
    return JsonResponse({
        "posts": posts_list,
        "has_next": posts_page.has_next(),
        "has_previous": posts_page.has_previous(),
        "page": posts_page.number,
        "total_pages": paginator.num_pages
    })


def login_view(request):
    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "network/login.html", {
                "message": "Invalid username and/or password."
            })
    else:
        return render(request, "network/login.html")


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        
        if password != confirmation:
            return render(request, "network/register.html", {
                "message": "Passwords must match."
            })
        
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "network/register.html", {
                "message": "Username already taken."
            })
        
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "network/register.html")
