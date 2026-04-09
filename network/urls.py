from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("register", views.register, name="register"),
    path("following", views.following_page, name="following"),
    path("following/json", views.following_posts_json, name="following_json"),
    
    path("posts/all/", views.posts, name="posts"),
    path("posts/all/<str:username>/", views.posts, name="user_posts"),
    path("create_post", views.create_post, name="create_post"),
    path("edit_post/<int:post_id>", views.edit_post, name="edit_post"),
    path("like/<int:post_id>", views.like_post, name="like_post"),
    path("follow/<str:username>", views.follow_toggle, name="follow_toggle"),
    path("profile/<str:username>", views.profile, name="profile"),
]
