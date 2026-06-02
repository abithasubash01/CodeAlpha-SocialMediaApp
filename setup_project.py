"""
========================================================
  SOCIAL MEDIA PLATFORM - Django Setup Script
  Run: python setup_project.py
  Then: cd socialmedia && python manage.py runserver
========================================================
"""

import os, sys, subprocess, textwrap

BASE = "socialmedia"

FILES = {}

# ─── manage.py ───────────────────────────────────────────────────────────────
FILES["manage.py"] = '''#!/usr/bin/env python
import os, sys
def main():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "socialmedia.settings")
    from django.core.management import execute_from_command_line
    execute_from_command_line(sys.argv)
if __name__ == "__main__":
    main()
'''

# ─── socialmedia/__init__.py ──────────────────────────────────────────────────
FILES["socialmedia/__init__.py"] = ""

# ─── socialmedia/settings.py ─────────────────────────────────────────────────
FILES["socialmedia/settings.py"] = '''
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SECRET_KEY = "django-insecure-socialmedia-secret-key-2024"
DEBUG = True
ALLOWED_HOSTS = ["*"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "core",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "socialmedia.urls"

TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [BASE_DIR / "templates"],
    "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.debug",
        "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
    ]},
}]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
AUTH_USER_MODEL = "auth.User"
LOGIN_URL = "/login/"
LOGIN_REDIRECT_URL = "/"
LOGOUT_REDIRECT_URL = "/login/"
'''

# ─── socialmedia/urls.py ──────────────────────────────────────────────────────
FILES["socialmedia/urls.py"] = '''
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("core.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
'''

# ─── core/__init__.py ────────────────────────────────────────────────────────
FILES["core/__init__.py"] = ""

# ─── core/models.py ──────────────────────────────────────────────────────────
FILES["core/models.py"] = '''
from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    user       = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    bio        = models.TextField(blank=True, max_length=300)
    avatar     = models.ImageField(upload_to="avatars/", blank=True, null=True)
    website    = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} Profile"

    def followers_count(self):
        return Follow.objects.filter(following=self.user).count()

    def following_count(self):
        return Follow.objects.filter(follower=self.user).count()

    def posts_count(self):
        return Post.objects.filter(author=self.user).count()


class Follow(models.Model):
    follower  = models.ForeignKey(User, on_delete=models.CASCADE, related_name="following_set")
    following = models.ForeignKey(User, on_delete=models.CASCADE, related_name="followers_set")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("follower", "following")

    def __str__(self):
        return f"{self.follower} → {self.following}"


class Post(models.Model):
    author     = models.ForeignKey(User, on_delete=models.CASCADE, related_name="posts")
    content    = models.TextField(max_length=1000)
    image      = models.ImageField(upload_to="posts/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.author.username}: {self.content[:40]}"

    def likes_count(self):
        return Like.objects.filter(post=self).count()

    def comments_count(self):
        return Comment.objects.filter(post=self).count()


class Like(models.Model):
    user       = models.ForeignKey(User, on_delete=models.CASCADE, related_name="likes")
    post       = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="likes")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "post")

    def __str__(self):
        return f"{self.user.username} liked {self.post.id}"


class Comment(models.Model):
    author     = models.ForeignKey(User, on_delete=models.CASCADE, related_name="comments")
    post       = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="comments")
    content    = models.TextField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.author.username} on post {self.post.id}"
'''

# ─── core/forms.py ───────────────────────────────────────────────────────────
FILES["core/forms.py"] = '''
from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Profile, Post, Comment

class RegisterForm(UserCreationForm):
    email      = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name  = forms.CharField(max_length=30, required=True)

    class Meta:
        model  = User
        fields = ["username","first_name","last_name","email","password1","password2"]

class ProfileForm(forms.ModelForm):
    class Meta:
        model  = Profile
        fields = ["bio","avatar","website"]
        widgets = {
            "bio": forms.Textarea(attrs={"rows": 3, "placeholder": "Tell us about yourself..."}),
        }

class PostForm(forms.ModelForm):
    class Meta:
        model  = Post
        fields = ["content","image"]
        widgets = {
            "content": forms.Textarea(attrs={"rows": 3, "placeholder": "What\'s on your mind?", "id": "post-content"}),
        }

class CommentForm(forms.ModelForm):
    class Meta:
        model  = Comment
        fields = ["content"]
        widgets = {
            "content": forms.TextInput(attrs={"placeholder": "Write a comment..."}),
        }
'''

# ─── core/views.py ───────────────────────────────────────────────────────────
FILES["core/views.py"] = '''
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.db.models import Q
from django.contrib import messages
from .models import Profile, Post, Like, Comment, Follow
from .forms import RegisterForm, ProfileForm, PostForm, CommentForm
from django.db import IntegrityError

# ── Auto-create profile signal (inline) ──────────────────────────────────────
from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.get_or_create(user=instance)

# ── Auth ──────────────────────────────────────────────────────────────────────
def register_view(request):
    if request.user.is_authenticated:
        return redirect("feed")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        Profile.objects.get_or_create(user=user)
        login(request, user)
        messages.success(request, f"Welcome to SocialHub, {user.first_name}!")
        return redirect("feed")
    return render(request, "auth/register.html", {"form": form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect("feed")
    error = None
    if request.method == "POST":
        user = authenticate(request, username=request.POST.get("username"), password=request.POST.get("password"))
        if user:
            login(request, user)
            return redirect(request.GET.get("next", "feed"))
        error = "Invalid username or password."
    return render(request, "auth/login.html", {"error": error})

@login_required
def logout_view(request):
    logout(request)
    return redirect("login")

# ── Feed ──────────────────────────────────────────────────────────────────────
@login_required
def feed_view(request):
    following_ids = Follow.objects.filter(follower=request.user).values_list("following_id", flat=True)
    posts = Post.objects.filter(
        Q(author__in=following_ids) | Q(author=request.user)
    ).select_related("author", "author__profile").prefetch_related("likes", "comments")

    form = PostForm()
    if request.method == "POST":
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            p = form.save(commit=False)
            p.author = request.user
            p.save()
            messages.success(request, "Post created!")
            return redirect("feed")

    liked_ids = Like.objects.filter(user=request.user).values_list("post_id", flat=True)
    suggestions = User.objects.exclude(id=request.user.id).exclude(id__in=following_ids).order_by("?")[:5]
    return render(request, "feed.html", {
        "posts": posts, "form": form,
        "liked_ids": list(liked_ids),
        "suggestions": suggestions,
    })

# ── Post detail ───────────────────────────────────────────────────────────────
@login_required
def post_detail(request, pk):
    post = get_object_or_404(Post, pk=pk)
    comments = post.comments.select_related("author", "author__profile")
    form = CommentForm()
    if request.method == "POST":
        form = CommentForm(request.POST)
        if form.is_valid():
            c = form.save(commit=False)
            c.author = request.user
            c.post   = post
            c.save()
            return redirect("post_detail", pk=pk)
    liked = Like.objects.filter(user=request.user, post=post).exists()
    return render(request, "post_detail.html", {
        "post": post, "comments": comments,
        "form": form, "liked": liked,
    })

@login_required
def delete_post(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    if request.method == "POST":
        post.delete()
        messages.success(request, "Post deleted.")
    return redirect("feed")

# ── Like (AJAX) ───────────────────────────────────────────────────────────────
@login_required
def toggle_like(request, pk):
    post = get_object_or_404(Post, pk=pk)
    like = Like.objects.filter(user=request.user, post=post)
    if like.exists():
        like.delete()
        liked = False
    else:
        Like.objects.create(user=request.user, post=post)
        liked = True
    return JsonResponse({"liked": liked, "count": post.likes_count()})

# ── Follow (AJAX) ─────────────────────────────────────────────────────────────
@login_required
def toggle_follow(request, username):
    target = get_object_or_404(User, username=username)
    if target == request.user:
        return JsonResponse({"error": "Cannot follow yourself"}, status=400)
    follow = Follow.objects.filter(follower=request.user, following=target)
    if follow.exists():
        follow.delete()
        following = False
    else:
        Follow.objects.create(follower=request.user, following=target)
        following = True
    return JsonResponse({
        "following": following,
        "followers_count": target.profile.followers_count(),
    })

# ── Profile ───────────────────────────────────────────────────────────────────
@login_required
def profile_view(request, username):
    user = get_object_or_404(User, username=username)
    profile, _ = Profile.objects.get_or_create(user=user)
    posts = user.posts.all()
    is_following = Follow.objects.filter(follower=request.user, following=user).exists()
    liked_ids = Like.objects.filter(user=request.user).values_list("post_id", flat=True)
    followers = Follow.objects.filter(following=user).select_related("follower","follower__profile")
    following = Follow.objects.filter(follower=user).select_related("following","following__profile")
    return render(request, "profile.html", {
        "profile_user": user, "profile": profile,
        "posts": posts, "is_following": is_following,
        "liked_ids": list(liked_ids),
        "followers": followers, "following": following,
    })

@login_required
def edit_profile(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    form = ProfileForm(request.POST or None, request.FILES or None, instance=profile)
    user = request.user
    if request.method == "POST":
        if form.is_valid():
            form.save()
            user.first_name = request.POST.get("first_name", user.first_name)
            user.last_name  = request.POST.get("last_name",  user.last_name)
            user.email      = request.POST.get("email",      user.email)
            user.save()
            messages.success(request, "Profile updated!")
            return redirect("profile", username=user.username)
    return render(request, "edit_profile.html", {"form": form, "profile_user": user})

# ── Search ────────────────────────────────────────────────────────────────────
@login_required
def search_view(request):
    q = request.GET.get("q", "").strip()
    users, posts = [], []
    if q:
        users = User.objects.filter(
            Q(username__icontains=q)|Q(first_name__icontains=q)|Q(last_name__icontains=q)
        ).exclude(id=request.user.id).select_related("profile")
        posts = Post.objects.filter(content__icontains=q).select_related("author","author__profile")
    following_ids = Follow.objects.filter(follower=request.user).values_list("following_id", flat=True)
    return render(request, "search.html", {
        "q": q, "users": users, "posts": posts,
        "following_ids": list(following_ids),
    })

# ── Notifications (simple) ────────────────────────────────────────────────────
@login_required
def notifications_view(request):
    recent_likes = Like.objects.filter(
        post__author=request.user
    ).exclude(user=request.user).select_related("user","user__profile","post").order_by("-created_at")[:20]
    recent_comments = Comment.objects.filter(
        post__author=request.user
    ).exclude(author=request.user).select_related("author","author__profile","post").order_by("-created_at")[:20]
    recent_follows = Follow.objects.filter(
        following=request.user
    ).select_related("follower","follower__profile").order_by("-created_at")[:20]
    return render(request, "notifications.html", {
        "recent_likes": recent_likes,
        "recent_comments": recent_comments,
        "recent_follows": recent_follows,
    })
'''

# ─── core/urls.py ────────────────────────────────────────────────────────────
FILES["core/urls.py"] = '''
from django.urls import path
from . import views

urlpatterns = [
    path("",                          views.feed_view,       name="feed"),
    path("register/",                 views.register_view,   name="register"),
    path("login/",                    views.login_view,      name="login"),
    path("logout/",                   views.logout_view,     name="logout"),
    path("post/<int:pk>/",            views.post_detail,     name="post_detail"),
    path("post/<int:pk>/delete/",     views.delete_post,     name="delete_post"),
    path("post/<int:pk>/like/",       views.toggle_like,     name="toggle_like"),
    path("profile/<str:username>/",   views.profile_view,    name="profile"),
    path("profile/<str:username>/follow/", views.toggle_follow, name="toggle_follow"),
    path("edit-profile/",             views.edit_profile,    name="edit_profile"),
    path("search/",                   views.search_view,     name="search"),
    path("notifications/",            views.notifications_view, name="notifications"),
]
'''

# ─── core/admin.py ───────────────────────────────────────────────────────────
FILES["core/admin.py"] = '''
from django.contrib import admin
from .models import Profile, Post, Like, Comment, Follow

admin.site.register(Profile)
admin.site.register(Post)
admin.site.register(Like)
admin.site.register(Comment)
admin.site.register(Follow)
'''

# ─── core/apps.py ────────────────────────────────────────────────────────────
FILES["core/apps.py"] = '''
from django.apps import AppConfig
class CoreConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "core"
    def ready(self):
        import core.views  # registers signals
'''

# ─── templates/base.html ─────────────────────────────────────────────────────
FILES["templates/base.html"] = r'''
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1.0"/>
<title>{% block title %}SocialHub{% endblock %}</title>
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:wght@300;400;500&display=swap" rel="stylesheet"/>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css"/>
<style>
:root{
  --bg:#0a0a0f;--surface:#13131a;--card:#1a1a24;--border:#2a2a3a;
  --accent:#7c6aff;--accent2:#ff6a9e;--accent3:#6affdb;
  --text:#e8e8f0;--muted:#7a7a9a;--white:#ffffff;
  --radius:16px;--shadow:0 8px 32px rgba(0,0,0,.4);
}
*{margin:0;padding:0;box-sizing:border-box;}
body{background:var(--bg);color:var(--text);font-family:'DM Sans',sans-serif;min-height:100vh;}
a{color:inherit;text-decoration:none;}
img{max-width:100%;}

/* ── NAV ── */
nav{
  position:sticky;top:0;z-index:100;
  background:rgba(10,10,15,.85);backdrop-filter:blur(20px);
  border-bottom:1px solid var(--border);
  display:flex;align-items:center;justify-content:space-between;
  padding:0 24px;height:60px;
}
.nav-logo{
  font-family:'Syne',sans-serif;font-weight:800;font-size:1.4rem;
  background:linear-gradient(135deg,var(--accent),var(--accent2));
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;
  background-clip:text;
}
.nav-links{display:flex;align-items:center;gap:4px;}
.nav-links a{
  display:flex;align-items:center;gap:8px;
  padding:8px 14px;border-radius:10px;
  font-size:.88rem;font-weight:500;color:var(--muted);
  transition:all .2s;
}
.nav-links a:hover,.nav-links a.active{color:var(--text);background:var(--card);}
.nav-search{
  display:flex;align-items:center;gap:8px;
  background:var(--card);border:1px solid var(--border);
  border-radius:10px;padding:6px 14px;
}
.nav-search input{
  background:none;border:none;outline:none;
  color:var(--text);font-family:'DM Sans',sans-serif;font-size:.88rem;width:200px;
}
.nav-search input::placeholder{color:var(--muted);}

/* ── LAYOUT ── */
.layout{display:grid;grid-template-columns:240px 1fr 280px;gap:24px;max-width:1200px;margin:0 auto;padding:24px 16px;}
.sidebar-left,.sidebar-right{position:sticky;top:84px;height:fit-content;}

/* ── CARDS ── */
.card{background:var(--card);border:1px solid var(--border);border-radius:var(--radius);padding:20px;}
.card-title{font-family:'Syne',sans-serif;font-weight:700;font-size:1rem;margin-bottom:16px;color:var(--text);}

/* ── SIDEBAR USER ── */
.sidebar-user{display:flex;flex-direction:column;align-items:center;text-align:center;gap:10px;padding:24px 20px;}
.sidebar-avatar{width:72px;height:72px;border-radius:50%;object-fit:cover;border:2px solid var(--accent);}
.sidebar-avatar-placeholder{
  width:72px;height:72px;border-radius:50%;
  background:linear-gradient(135deg,var(--accent),var(--accent2));
  display:flex;align-items:center;justify-content:center;
  font-family:'Syne',sans-serif;font-weight:700;font-size:1.6rem;color:#fff;
  border:2px solid var(--accent);
}
.sidebar-name{font-family:'Syne',sans-serif;font-weight:700;font-size:1rem;}
.sidebar-username{color:var(--muted);font-size:.82rem;}
.sidebar-stats{display:flex;gap:16px;margin-top:4px;}
.stat{display:flex;flex-direction:column;align-items:center;}
.stat-num{font-family:'Syne',sans-serif;font-weight:700;font-size:1rem;}
.stat-label{color:var(--muted);font-size:.75rem;}
.sidebar-nav{width:100%;display:flex;flex-direction:column;gap:2px;margin-top:8px;}
.sidebar-nav a{
  display:flex;align-items:center;gap:10px;padding:10px 14px;
  border-radius:10px;font-size:.9rem;color:var(--muted);transition:all .2s;
}
.sidebar-nav a:hover,.sidebar-nav a.active{color:var(--text);background:rgba(124,106,255,.12);}
.sidebar-nav a i{width:18px;text-align:center;}

/* ── POST FORM ── */
.post-form-card{margin-bottom:20px;}
.post-form-inner{display:flex;gap:12px;align-items:flex-start;}
.post-form-avatar{
  width:40px;height:40px;border-radius:50%;flex-shrink:0;
  background:linear-gradient(135deg,var(--accent),var(--accent2));
  display:flex;align-items:center;justify-content:center;
  font-family:'Syne',sans-serif;font-weight:700;color:#fff;font-size:.95rem;
  overflow:hidden;
}
.post-form-avatar img{width:100%;height:100%;object-fit:cover;}
.post-form-fields{flex:1;display:flex;flex-direction:column;gap:10px;}
.post-form-fields textarea{
  background:var(--surface);border:1px solid var(--border);
  border-radius:12px;padding:12px 16px;color:var(--text);
  font-family:'DM Sans',sans-serif;font-size:.95rem;
  resize:none;outline:none;min-height:80px;transition:border-color .2s;width:100%;
}
.post-form-fields textarea:focus{border-color:var(--accent);}
.post-form-actions{display:flex;align-items:center;justify-content:space-between;}
.post-form-actions label{
  display:flex;align-items:center;gap:6px;color:var(--muted);
  font-size:.85rem;cursor:pointer;transition:color .2s;
}
.post-form-actions label:hover{color:var(--accent);}
.post-form-actions input[type=file]{display:none;}

/* ── BUTTONS ── */
.btn{
  display:inline-flex;align-items:center;gap:6px;
  padding:8px 18px;border-radius:10px;border:none;
  font-family:'DM Sans',sans-serif;font-size:.88rem;font-weight:500;
  cursor:pointer;transition:all .2s;
}
.btn-primary{background:linear-gradient(135deg,var(--accent),var(--accent2));color:#fff;}
.btn-primary:hover{opacity:.9;transform:translateY(-1px);}
.btn-outline{background:transparent;border:1px solid var(--border);color:var(--muted);}
.btn-outline:hover{border-color:var(--accent);color:var(--accent);}
.btn-sm{padding:6px 14px;font-size:.82rem;}
.btn-danger{background:rgba(255,80,80,.15);color:#ff5050;border:1px solid rgba(255,80,80,.3);}
.btn-danger:hover{background:rgba(255,80,80,.25);}
.btn-follow{background:linear-gradient(135deg,var(--accent),var(--accent2));color:#fff;}
.btn-follow.following{background:transparent;border:1px solid var(--border);color:var(--muted);}

/* ── POST CARD ── */
.post-card{margin-bottom:16px;transition:transform .2s;}
.post-card:hover{transform:translateY(-2px);}
.post-header{display:flex;align-items:center;gap:10px;margin-bottom:12px;}
.post-avatar{
  width:40px;height:40px;border-radius:50%;overflow:hidden;flex-shrink:0;
  background:linear-gradient(135deg,var(--accent),var(--accent2));
  display:flex;align-items:center;justify-content:center;
  font-family:'Syne',sans-serif;font-weight:700;color:#fff;font-size:.9rem;
}
.post-avatar img{width:100%;height:100%;object-fit:cover;}
.post-author{font-weight:600;font-size:.92rem;}
.post-author a:hover{color:var(--accent);}
.post-time{color:var(--muted);font-size:.78rem;}
.post-content{font-size:.95rem;line-height:1.6;margin-bottom:12px;color:var(--text);}
.post-image{border-radius:12px;width:100%;max-height:400px;object-fit:cover;margin-bottom:12px;}
.post-actions{display:flex;align-items:center;gap:16px;padding-top:10px;border-top:1px solid var(--border);}
.post-action-btn{
  display:flex;align-items:center;gap:6px;
  background:none;border:none;color:var(--muted);
  font-family:'DM Sans',sans-serif;font-size:.85rem;
  cursor:pointer;transition:all .2s;padding:6px 10px;border-radius:8px;
}
.post-action-btn:hover{color:var(--accent2);background:rgba(255,106,158,.08);}
.post-action-btn.liked{color:var(--accent2);}
.post-action-btn.comment-btn:hover{color:var(--accent);background:rgba(124,106,255,.08);}
.post-spacer{flex:1;}

/* ── SUGGESTIONS ── */
.suggestion-item{display:flex;align-items:center;gap:10px;margin-bottom:12px;}
.suggestion-avatar{
  width:36px;height:36px;border-radius:50%;flex-shrink:0;
  background:linear-gradient(135deg,var(--accent3),var(--accent));
  display:flex;align-items:center;justify-content:center;
  font-family:'Syne',sans-serif;font-weight:700;color:#fff;font-size:.82rem;
  overflow:hidden;
}
.suggestion-avatar img{width:100%;height:100%;object-fit:cover;}
.suggestion-info{flex:1;min-width:0;}
.suggestion-name{font-size:.88rem;font-weight:500;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
.suggestion-user{color:var(--muted);font-size:.78rem;}

/* ── PROFILE ── */
.profile-cover{
  height:160px;border-radius:var(--radius);
  background:linear-gradient(135deg,var(--accent) 0%,var(--accent2) 50%,var(--accent3) 100%);
  margin-bottom:-50px;
}
.profile-info{padding:0 24px 20px;}
.profile-avatar-wrap{margin-bottom:12px;}
.profile-avatar-large{
  width:96px;height:96px;border-radius:50%;border:4px solid var(--card);
  overflow:hidden;background:linear-gradient(135deg,var(--accent),var(--accent2));
  display:flex;align-items:center;justify-content:center;
  font-family:'Syne',sans-serif;font-weight:700;color:#fff;font-size:2rem;
}
.profile-avatar-large img{width:100%;height:100%;object-fit:cover;}
.profile-name{font-family:'Syne',sans-serif;font-weight:800;font-size:1.4rem;}
.profile-handle{color:var(--muted);font-size:.9rem;margin-bottom:8px;}
.profile-bio{font-size:.9rem;color:var(--muted);line-height:1.5;margin-bottom:16px;max-width:500px;}
.profile-stats{display:flex;gap:24px;margin-bottom:16px;}
.profile-stat{display:flex;flex-direction:column;}
.profile-stat-num{font-family:'Syne',sans-serif;font-weight:700;font-size:1.1rem;}
.profile-stat-label{color:var(--muted);font-size:.78rem;}
.profile-actions{display:flex;gap:10px;}
.profile-posts-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:20px;}

/* ── COMMENTS ── */
.comment-item{display:flex;gap:10px;margin-bottom:14px;}
.comment-avatar{
  width:34px;height:34px;border-radius:50%;flex-shrink:0;
  background:linear-gradient(135deg,var(--accent),var(--accent3));
  display:flex;align-items:center;justify-content:center;
  font-family:'Syne',sans-serif;font-weight:700;color:#fff;font-size:.78rem;
  overflow:hidden;
}
.comment-avatar img{width:100%;height:100%;object-fit:cover;}
.comment-bubble{background:var(--surface);border-radius:12px;padding:10px 14px;flex:1;}
.comment-author{font-weight:600;font-size:.85rem;margin-bottom:2px;}
.comment-author a:hover{color:var(--accent);}
.comment-content{font-size:.88rem;color:var(--muted);line-height:1.5;}
.comment-time{font-size:.75rem;color:var(--muted);margin-top:4px;}

/* ── FORMS ── */
.form-group{margin-bottom:18px;}
.form-label{display:block;font-size:.85rem;color:var(--muted);margin-bottom:6px;font-weight:500;}
.form-input{
  width:100%;background:var(--surface);border:1px solid var(--border);
  border-radius:10px;padding:10px 14px;color:var(--text);
  font-family:'DM Sans',sans-serif;font-size:.9rem;outline:none;transition:border-color .2s;
}
.form-input:focus{border-color:var(--accent);}
.form-error{color:#ff6b6b;font-size:.8rem;margin-top:4px;}

/* ── AUTH PAGES ── */
.auth-wrap{min-height:100vh;display:flex;align-items:center;justify-content:center;padding:24px;}
.auth-card{width:100%;max-width:420px;background:var(--card);border:1px solid var(--border);border-radius:24px;padding:40px;}
.auth-logo{font-family:'Syne',sans-serif;font-weight:800;font-size:1.8rem;text-align:center;margin-bottom:8px;
  background:linear-gradient(135deg,var(--accent),var(--accent2));-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;}
.auth-subtitle{text-align:center;color:var(--muted);font-size:.9rem;margin-bottom:28px;}
.auth-footer{text-align:center;margin-top:20px;font-size:.85rem;color:var(--muted);}
.auth-footer a{color:var(--accent);}

/* ── MISC ── */
.tag{
  display:inline-flex;align-items:center;
  padding:4px 10px;border-radius:20px;font-size:.75rem;font-weight:500;
}
.tag-accent{background:rgba(124,106,255,.15);color:var(--accent);}
.messages-wrap{max-width:600px;margin:16px auto 0;}
.alert{padding:12px 16px;border-radius:10px;font-size:.88rem;margin-bottom:8px;}
.alert-success{background:rgba(106,255,219,.1);border:1px solid rgba(106,255,219,.3);color:var(--accent3);}
.alert-error{background:rgba(255,80,80,.1);border:1px solid rgba(255,80,80,.3);color:#ff6b6b;}
.empty-state{text-align:center;padding:48px 20px;color:var(--muted);}
.empty-state i{font-size:2.5rem;margin-bottom:12px;display:block;opacity:.4;}
.empty-state p{font-size:.9rem;}
.notification-item{
  display:flex;align-items:flex-start;gap:12px;
  padding:14px 0;border-bottom:1px solid var(--border);
}
.notification-item:last-child{border-bottom:none;}
.notif-icon{
  width:36px;height:36px;border-radius:50%;
  display:flex;align-items:center;justify-content:center;font-size:.9rem;flex-shrink:0;
}
.notif-like{background:rgba(255,106,158,.15);color:var(--accent2);}
.notif-comment{background:rgba(124,106,255,.15);color:var(--accent);}
.notif-follow{background:rgba(106,255,219,.15);color:var(--accent3);}
.section-label{
  font-family:'Syne',sans-serif;font-weight:700;font-size:.8rem;
  text-transform:uppercase;letter-spacing:.1em;color:var(--muted);
  margin:20px 0 12px;
}
@media(max-width:900px){
  .layout{grid-template-columns:1fr;}.sidebar-left,.sidebar-right{display:none;}
}
</style>
</head>
<body>
{% if user.is_authenticated %}
<nav>
  <a href="{% url 'feed' %}" class="nav-logo"><i class="fa-solid fa-circle-nodes"></i> SocialHub</a>
  <form class="nav-search" method="GET" action="{% url 'search' %}">
    <i class="fa-solid fa-magnifying-glass" style="color:var(--muted);font-size:.85rem;"></i>
    <input name="q" placeholder="Search people, posts…" value="{{ request.GET.q }}"/>
  </form>
  <div class="nav-links">
    <a href="{% url 'feed' %}" {% if request.resolver_match.url_name == 'feed' %}class="active"{% endif %}><i class="fa-solid fa-house"></i> Home</a>
    <a href="{% url 'notifications' %}" {% if request.resolver_match.url_name == 'notifications' %}class="active"{% endif %}><i class="fa-solid fa-bell"></i></a>
    <a href="{% url 'profile' user.username %}"><i class="fa-solid fa-user"></i> Profile</a>
    <a href="{% url 'logout' %}"><i class="fa-solid fa-arrow-right-from-bracket"></i></a>
  </div>
</nav>
{% endif %}
{% if messages %}
<div class="messages-wrap">
  {% for msg in messages %}
    <div class="alert alert-{% if msg.tags == 'error' %}error{% else %}success{% endif %}">{{ msg }}</div>
  {% endfor %}
</div>
{% endif %}
{% block content %}{% endblock %}
</body>
</html>
'''

# ─── templates/auth/login.html ───────────────────────────────────────────────
FILES["templates/auth/login.html"] = '''
{% extends "base.html" %}
{% block title %}Login — SocialHub{% endblock %}
{% block content %}
<div class="auth-wrap">
  <div class="auth-card">
    <div class="auth-logo"><i class="fa-solid fa-circle-nodes"></i> SocialHub</div>
    <p class="auth-subtitle">Sign in to connect with your world</p>
    {% if error %}<div class="alert alert-error">{{ error }}</div>{% endif %}
    <form method="POST">
      {% csrf_token %}
      <div class="form-group">
        <label class="form-label">Username</label>
        <input class="form-input" name="username" type="text" placeholder="Enter username" required/>
      </div>
      <div class="form-group">
        <label class="form-label">Password</label>
        <input class="form-input" name="password" type="password" placeholder="Enter password" required/>
      </div>
      <button class="btn btn-primary" style="width:100%;justify-content:center;padding:12px;" type="submit">Sign In</button>
    </form>
    <div class="auth-footer">Don\'t have an account? <a href="{% url 'register' %}">Sign up</a></div>
  </div>
</div>
{% endblock %}
'''

# ─── templates/auth/register.html ────────────────────────────────────────────
FILES["templates/auth/register.html"] = '''
{% extends "base.html" %}
{% block title %}Register — SocialHub{% endblock %}
{% block content %}
<div class="auth-wrap">
  <div class="auth-card">
    <div class="auth-logo"><i class="fa-solid fa-circle-nodes"></i> SocialHub</div>
    <p class="auth-subtitle">Create your account today</p>
    <form method="POST">
      {% csrf_token %}
      {% for field in form %}
      <div class="form-group">
        <label class="form-label">{{ field.label }}</label>
        <input class="form-input" name="{{ field.html_name }}" type="{% if 'password' in field.html_name %}password{% elif field.html_name == 'email' %}email{% else %}text{% endif %}" placeholder="{{ field.label }}" value="{{ field.value|default:'' }}"/>
        {% if field.errors %}<div class="form-error">{{ field.errors.0 }}</div>{% endif %}
      </div>
      {% endfor %}
      <button class="btn btn-primary" style="width:100%;justify-content:center;padding:12px;" type="submit">Create Account</button>
    </form>
    <div class="auth-footer">Already have an account? <a href="{% url 'login' %}">Sign in</a></div>
  </div>
</div>
{% endblock %}
'''

# ─── templates/feed.html ─────────────────────────────────────────────────────
FILES["templates/feed.html"] = r'''
{% extends "base.html" %}
{% block title %}Feed — SocialHub{% endblock %}
{% block content %}
<div class="layout">
  <!-- LEFT SIDEBAR -->
  <aside class="sidebar-left">
    <div class="card sidebar-user">
      <div class="sidebar-avatar-placeholder">{{ user.first_name.0|upper }}{{ user.last_name.0|upper }}</div>
      <div>
        <div class="sidebar-name">{{ user.get_full_name|default:user.username }}</div>
        <div class="sidebar-username">@{{ user.username }}</div>
      </div>
      <div class="sidebar-stats">
        <div class="stat"><span class="stat-num">{{ user.posts.count }}</span><span class="stat-label">Posts</span></div>
        <div class="stat"><span class="stat-num">{{ user.profile.followers_count }}</span><span class="stat-label">Followers</span></div>
        <div class="stat"><span class="stat-num">{{ user.profile.following_count }}</span><span class="stat-label">Following</span></div>
      </div>
      <nav class="sidebar-nav">
        <a href="{% url 'feed' %}" class="active"><i class="fa-solid fa-house"></i> Home Feed</a>
        <a href="{% url 'profile' user.username %}"><i class="fa-solid fa-user"></i> My Profile</a>
        <a href="{% url 'notifications' %}"><i class="fa-solid fa-bell"></i> Notifications</a>
        <a href="{% url 'search' %}"><i class="fa-solid fa-magnifying-glass"></i> Search</a>
        <a href="{% url 'edit_profile' %}"><i class="fa-solid fa-pen-to-square"></i> Edit Profile</a>
        <a href="{% url 'logout' %}"><i class="fa-solid fa-arrow-right-from-bracket"></i> Logout</a>
      </nav>
    </div>
  </aside>

  <!-- MAIN FEED -->
  <main>
    <!-- Post Form -->
    <div class="card post-form-card">
      <form method="POST" enctype="multipart/form-data">
        {% csrf_token %}
        <div class="post-form-inner">
          <div class="post-form-avatar">{{ user.first_name.0|upper }}{{ user.last_name.0|upper }}</div>
          <div class="post-form-fields">
            {{ form.content }}
            <div class="post-form-actions">
              <label for="id_image"><i class="fa-solid fa-image"></i> Photo</label>
              {{ form.image }}
              <button type="submit" class="btn btn-primary btn-sm"><i class="fa-solid fa-paper-plane"></i> Post</button>
            </div>
          </div>
        </div>
      </form>
    </div>

    <!-- Posts -->
    {% for post in posts %}
    <div class="card post-card">
      <div class="post-header">
        <div class="post-avatar">
          {% if post.author.profile.avatar %}<img src="{{ post.author.profile.avatar.url }}" alt=""/>{% else %}{{ post.author.first_name.0|upper }}{{ post.author.last_name.0|upper }}{% endif %}
        </div>
        <div>
          <div class="post-author"><a href="{% url 'profile' post.author.username %}">{{ post.author.get_full_name|default:post.author.username }}</a></div>
          <div class="post-time">@{{ post.author.username }} · {{ post.created_at|timesince }} ago</div>
        </div>
        {% if post.author == user %}
        <div style="margin-left:auto;">
          <form method="POST" action="{% url 'delete_post' post.pk %}" style="display:inline;">
            {% csrf_token %}
            <button type="submit" class="btn btn-danger btn-sm" onclick="return confirm('Delete this post?')"><i class="fa-solid fa-trash"></i></button>
          </form>
        </div>
        {% endif %}
      </div>
      <p class="post-content">{{ post.content }}</p>
      {% if post.image %}<img class="post-image" src="{{ post.image.url }}" alt=""/>{% endif %}
      <div class="post-actions">
        <button class="post-action-btn like-btn {% if post.pk in liked_ids %}liked{% endif %}" data-post="{{ post.pk }}">
          <i class="fa-{% if post.pk in liked_ids %}solid{% else %}regular{% endif %} fa-heart"></i>
          <span class="like-count">{{ post.likes_count }}</span>
        </button>
        <a class="post-action-btn comment-btn" href="{% url 'post_detail' post.pk %}">
          <i class="fa-regular fa-comment"></i> {{ post.comments_count }}
        </a>
        <div class="post-spacer"></div>
        <a class="post-action-btn" href="{% url 'post_detail' post.pk %}"><i class="fa-solid fa-arrow-up-right-from-square"></i> View</a>
      </div>
    </div>
    {% empty %}
    <div class="card empty-state"><i class="fa-regular fa-newspaper"></i><p>No posts yet. Follow people or create your first post!</p></div>
    {% endfor %}
  </main>

  <!-- RIGHT SIDEBAR -->
  <aside class="sidebar-right">
    <div class="card">
      <div class="card-title">People you may know</div>
      {% for u in suggestions %}
      <div class="suggestion-item">
        <div class="suggestion-avatar">
          {% if u.profile.avatar %}<img src="{{ u.profile.avatar.url }}" alt=""/>{% else %}{{ u.first_name.0|upper }}{{ u.last_name.0|upper }}{% endif %}
        </div>
        <div class="suggestion-info">
          <div class="suggestion-name"><a href="{% url 'profile' u.username %}">{{ u.get_full_name|default:u.username }}</a></div>
          <div class="suggestion-user">@{{ u.username }}</div>
        </div>
        <button class="btn btn-sm btn-follow follow-btn" data-username="{{ u.username }}" data-following="false">Follow</button>
      </div>
      {% empty %}
      <p style="color:var(--muted);font-size:.85rem;">No suggestions right now.</p>
      {% endfor %}
    </div>
  </aside>
</div>

<script>
const csrfToken = "{{ csrf_token }}";

// Like
document.querySelectorAll(".like-btn").forEach(btn => {
  btn.addEventListener("click", async () => {
    const id = btn.dataset.post;
    const res = await fetch(`/post/${id}/like/`, {method:"POST", headers:{"X-CSRFToken":csrfToken}});
    const data = await res.json();
    btn.querySelector(".like-count").textContent = data.count;
    btn.querySelector("i").className = data.liked ? "fa-solid fa-heart" : "fa-regular fa-heart";
    btn.classList.toggle("liked", data.liked);
  });
});

// Follow
document.querySelectorAll(".follow-btn").forEach(btn => {
  btn.addEventListener("click", async () => {
    const un = btn.dataset.username;
    const res = await fetch(`/profile/${un}/follow/`, {method:"POST", headers:{"X-CSRFToken":csrfToken}});
    const data = await res.json();
    const following = data.following;
    btn.textContent = following ? "Following" : "Follow";
    btn.classList.toggle("following", following);
    btn.dataset.following = following;
  });
});
</script>
{% endblock %}
'''

# ─── templates/post_detail.html ──────────────────────────────────────────────
FILES["templates/post_detail.html"] = r'''
{% extends "base.html" %}
{% block title %}Post by @{{ post.author.username }}{% endblock %}
{% block content %}
<div style="max-width:680px;margin:32px auto;padding:0 16px;">
  <a href="{% url 'feed' %}" class="btn btn-outline btn-sm" style="margin-bottom:20px;display:inline-flex;"><i class="fa-solid fa-arrow-left"></i> Back</a>
  <div class="card post-card">
    <div class="post-header">
      <div class="post-avatar">
        {% if post.author.profile.avatar %}<img src="{{ post.author.profile.avatar.url }}" alt=""/>{% else %}{{ post.author.first_name.0|upper }}{{ post.author.last_name.0|upper }}{% endif %}
      </div>
      <div>
        <div class="post-author"><a href="{% url 'profile' post.author.username %}">{{ post.author.get_full_name|default:post.author.username }}</a></div>
        <div class="post-time">@{{ post.author.username }} · {{ post.created_at|timesince }} ago</div>
      </div>
    </div>
    <p class="post-content" style="font-size:1.05rem;">{{ post.content }}</p>
    {% if post.image %}<img class="post-image" src="{{ post.image.url }}" alt=""/>{% endif %}
    <div class="post-actions">
      <button class="post-action-btn like-btn {% if liked %}liked{% endif %}" data-post="{{ post.pk }}">
        <i class="fa-{% if liked %}solid{% else %}regular{% endif %} fa-heart"></i>
        <span class="like-count">{{ post.likes_count }}</span>
      </button>
      <span class="post-action-btn"><i class="fa-regular fa-comment"></i> {{ post.comments_count }}</span>
    </div>
  </div>

  <!-- Comments -->
  <div class="card" style="margin-top:16px;">
    <div class="card-title">Comments</div>
    {% for comment in comments %}
    <div class="comment-item">
      <div class="comment-avatar">
        {% if comment.author.profile.avatar %}<img src="{{ comment.author.profile.avatar.url }}" alt=""/>{% else %}{{ comment.author.first_name.0|upper }}{{ comment.author.last_name.0|upper }}{% endif %}
      </div>
      <div class="comment-bubble">
        <div class="comment-author"><a href="{% url 'profile' comment.author.username %}">{{ comment.author.get_full_name|default:comment.author.username }}</a></div>
        <div class="comment-content">{{ comment.content }}</div>
        <div class="comment-time">{{ comment.created_at|timesince }} ago</div>
      </div>
    </div>
    {% empty %}
    <p style="color:var(--muted);font-size:.88rem;">No comments yet. Be the first!</p>
    {% endfor %}

    <!-- Comment form -->
    <form method="POST" style="margin-top:20px;display:flex;gap:10px;align-items:center;">
      {% csrf_token %}
      <div class="post-avatar" style="width:36px;height:36px;font-size:.82rem;flex-shrink:0;">{{ request.user.first_name.0|upper }}{{ request.user.last_name.0|upper }}</div>
      <input class="form-input" name="content" placeholder="Write a comment..." required style="flex:1;"/>
      <button class="btn btn-primary btn-sm" type="submit">Post</button>
    </form>
  </div>
</div>
<script>
const csrfToken = "{{ csrf_token }}";
document.querySelectorAll(".like-btn").forEach(btn => {
  btn.addEventListener("click", async () => {
    const id = btn.dataset.post;
    const res = await fetch(`/post/${id}/like/`, {method:"POST", headers:{"X-CSRFToken":csrfToken}});
    const data = await res.json();
    btn.querySelector(".like-count").textContent = data.count;
    btn.querySelector("i").className = data.liked ? "fa-solid fa-heart" : "fa-regular fa-heart";
    btn.classList.toggle("liked", data.liked);
  });
});
</script>
{% endblock %}
'''

# ─── templates/profile.html ──────────────────────────────────────────────────
FILES["templates/profile.html"] = r'''
{% extends "base.html" %}
{% block title %}@{{ profile_user.username }} — SocialHub{% endblock %}
{% block content %}
<div style="max-width:800px;margin:32px auto;padding:0 16px;">
  <div class="card" style="padding:0;overflow:hidden;">
    <div class="profile-cover"></div>
    <div class="profile-info">
      <div class="profile-avatar-wrap">
        <div class="profile-avatar-large">
          {% if profile.avatar %}<img src="{{ profile.avatar.url }}" alt=""/>{% else %}{{ profile_user.first_name.0|upper }}{{ profile_user.last_name.0|upper }}{% endif %}
        </div>
      </div>
      <div class="profile-name">{{ profile_user.get_full_name|default:profile_user.username }}</div>
      <div class="profile-handle">@{{ profile_user.username }}</div>
      {% if profile.bio %}<p class="profile-bio">{{ profile.bio }}</p>{% endif %}
      {% if profile.website %}<a href="{{ profile.website }}" style="color:var(--accent);font-size:.85rem;" target="_blank"><i class="fa-solid fa-link"></i> {{ profile.website }}</a>{% endif %}
      <div class="profile-stats" style="margin-top:16px;">
        <div class="profile-stat"><span class="profile-stat-num">{{ profile.posts_count }}</span><span class="profile-stat-label">Posts</span></div>
        <div class="profile-stat"><span class="profile-stat-num" id="followers-count">{{ profile.followers_count }}</span><span class="profile-stat-label">Followers</span></div>
        <div class="profile-stat"><span class="profile-stat-num">{{ profile.following_count }}</span><span class="profile-stat-label">Following</span></div>
      </div>
      <div class="profile-actions" style="margin-top:12px;">
        {% if profile_user == request.user %}
          <a href="{% url 'edit_profile' %}" class="btn btn-outline"><i class="fa-solid fa-pen"></i> Edit Profile</a>
        {% else %}
          <button class="btn btn-follow {% if is_following %}following{% endif %}" id="follow-btn" data-username="{{ profile_user.username }}" data-following="{{ is_following|lower }}">
            {% if is_following %}<i class="fa-solid fa-user-check"></i> Following{% else %}<i class="fa-solid fa-user-plus"></i> Follow{% endif %}
          </button>
        {% endif %}
      </div>
    </div>
  </div>

  <!-- Posts -->
  <div style="margin-top:24px;">
    <div class="section-label"><i class="fa-solid fa-grid-2"></i> Posts</div>
    {% for post in posts %}
    <div class="card post-card" style="margin-bottom:14px;">
      <p class="post-content">{{ post.content }}</p>
      {% if post.image %}<img class="post-image" src="{{ post.image.url }}" alt=""/>{% endif %}
      <div class="post-actions">
        <button class="post-action-btn like-btn {% if post.pk in liked_ids %}liked{% endif %}" data-post="{{ post.pk }}">
          <i class="fa-{% if post.pk in liked_ids %}solid{% else %}regular{% endif %} fa-heart"></i>
          <span class="like-count">{{ post.likes_count }}</span>
        </button>
        <a class="post-action-btn" href="{% url 'post_detail' post.pk %}"><i class="fa-regular fa-comment"></i> {{ post.comments_count }}</a>
        <span class="post-spacer"></span>
        <span style="color:var(--muted);font-size:.78rem;">{{ post.created_at|timesince }} ago</span>
      </div>
    </div>
    {% empty %}
    <div class="card empty-state"><i class="fa-regular fa-newspaper"></i><p>No posts yet.</p></div>
    {% endfor %}
  </div>

  <!-- Followers / Following -->
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:24px;">
    <div class="card">
      <div class="card-title">Followers</div>
      {% for f in followers %}
      <div class="suggestion-item">
        <div class="suggestion-avatar">{{ f.follower.first_name.0|upper }}{{ f.follower.last_name.0|upper }}</div>
        <div class="suggestion-info">
          <div class="suggestion-name"><a href="{% url 'profile' f.follower.username %}">{{ f.follower.get_full_name|default:f.follower.username }}</a></div>
          <div class="suggestion-user">@{{ f.follower.username }}</div>
        </div>
      </div>
      {% empty %}<p style="color:var(--muted);font-size:.85rem;">No followers yet.</p>{% endfor %}
    </div>
    <div class="card">
      <div class="card-title">Following</div>
      {% for f in following %}
      <div class="suggestion-item">
        <div class="suggestion-avatar">{{ f.following.first_name.0|upper }}{{ f.following.last_name.0|upper }}</div>
        <div class="suggestion-info">
          <div class="suggestion-name"><a href="{% url 'profile' f.following.username %}">{{ f.following.get_full_name|default:f.following.username }}</a></div>
          <div class="suggestion-user">@{{ f.following.username }}</div>
        </div>
      </div>
      {% empty %}<p style="color:var(--muted);font-size:.85rem;">Not following anyone.</p>{% endfor %}
    </div>
  </div>
</div>
<script>
const csrfToken = "{{ csrf_token }}";
const followBtn = document.getElementById("follow-btn");
if (followBtn) {
  followBtn.addEventListener("click", async () => {
    const un = followBtn.dataset.username;
    const res = await fetch(`/profile/${un}/follow/`, {method:"POST", headers:{"X-CSRFToken":csrfToken}});
    const data = await res.json();
    const following = data.following;
    followBtn.innerHTML = following
      ? '<i class="fa-solid fa-user-check"></i> Following'
      : '<i class="fa-solid fa-user-plus"></i> Follow';
    followBtn.classList.toggle("following", following);
    document.getElementById("followers-count").textContent = data.followers_count;
  });
}
document.querySelectorAll(".like-btn").forEach(btn => {
  btn.addEventListener("click", async () => {
    const id = btn.dataset.post;
    const res = await fetch(`/post/${id}/like/`, {method:"POST", headers:{"X-CSRFToken":csrfToken}});
    const data = await res.json();
    btn.querySelector(".like-count").textContent = data.count;
    btn.querySelector("i").className = data.liked ? "fa-solid fa-heart" : "fa-regular fa-heart";
    btn.classList.toggle("liked", data.liked);
  });
});
</script>
{% endblock %}
'''

# ─── templates/edit_profile.html ─────────────────────────────────────────────
FILES["templates/edit_profile.html"] = r'''
{% extends "base.html" %}
{% block title %}Edit Profile — SocialHub{% endblock %}
{% block content %}
<div style="max-width:500px;margin:40px auto;padding:0 16px;">
  <div class="card">
    <div class="card-title" style="font-size:1.2rem;">Edit Profile</div>
    <form method="POST" enctype="multipart/form-data">
      {% csrf_token %}
      <div class="form-group">
        <label class="form-label">First Name</label>
        <input class="form-input" name="first_name" value="{{ profile_user.first_name }}"/>
      </div>
      <div class="form-group">
        <label class="form-label">Last Name</label>
        <input class="form-input" name="last_name" value="{{ profile_user.last_name }}"/>
      </div>
      <div class="form-group">
        <label class="form-label">Email</label>
        <input class="form-input" name="email" type="email" value="{{ profile_user.email }}"/>
      </div>
      {% for field in form %}
      <div class="form-group">
        <label class="form-label">{{ field.label }}</label>
        {% if field.html_name == 'bio' %}
          <textarea class="form-input" name="{{ field.html_name }}" rows="3" placeholder="Tell us about yourself…">{{ field.value|default:'' }}</textarea>
        {% else %}
          <input class="form-input" name="{{ field.html_name }}" type="{% if field.html_name == 'avatar' %}file{% else %}text{% endif %}" value="{% if field.html_name != 'avatar' %}{{ field.value|default:'' }}{% endif %}"/>
        {% endif %}
        {% if field.errors %}<div class="form-error">{{ field.errors.0 }}</div>{% endif %}
      </div>
      {% endfor %}
      <div style="display:flex;gap:10px;margin-top:4px;">
        <button class="btn btn-primary" type="submit">Save Changes</button>
        <a href="{% url 'profile' profile_user.username %}" class="btn btn-outline">Cancel</a>
      </div>
    </form>
  </div>
</div>
{% endblock %}
'''

# ─── templates/search.html ───────────────────────────────────────────────────
FILES["templates/search.html"] = r'''
{% extends "base.html" %}
{% block title %}Search — SocialHub{% endblock %}
{% block content %}
<div style="max-width:720px;margin:32px auto;padding:0 16px;">
  <div class="card" style="margin-bottom:20px;">
    <form method="GET">
      <div style="display:flex;gap:10px;">
        <input class="form-input" name="q" value="{{ q }}" placeholder="Search for people or posts…" style="flex:1;"/>
        <button class="btn btn-primary" type="submit"><i class="fa-solid fa-magnifying-glass"></i> Search</button>
      </div>
    </form>
  </div>
  {% if q %}
    {% if users %}
    <div class="section-label">People</div>
    <div class="card" style="margin-bottom:20px;">
      {% for u in users %}
      <div class="suggestion-item" style="padding:8px 0;">
        <div class="suggestion-avatar">{{ u.first_name.0|upper }}{{ u.last_name.0|upper }}</div>
        <div class="suggestion-info">
          <div class="suggestion-name"><a href="{% url 'profile' u.username %}">{{ u.get_full_name|default:u.username }}</a></div>
          <div class="suggestion-user">@{{ u.username }}</div>
        </div>
        <button class="btn btn-sm btn-follow follow-btn {% if u.id in following_ids %}following{% endif %}" data-username="{{ u.username }}" data-following="{% if u.id in following_ids %}true{% else %}false{% endif %}">
          {% if u.id in following_ids %}Following{% else %}Follow{% endif %}
        </button>
      </div>
      {% endfor %}
    </div>
    {% endif %}
    {% if posts %}
    <div class="section-label">Posts</div>
    {% for post in posts %}
    <div class="card post-card" style="margin-bottom:12px;">
      <div class="post-header">
        <div class="post-avatar">{{ post.author.first_name.0|upper }}{{ post.author.last_name.0|upper }}</div>
        <div>
          <div class="post-author"><a href="{% url 'profile' post.author.username %}">{{ post.author.get_full_name|default:post.author.username }}</a></div>
          <div class="post-time">{{ post.created_at|timesince }} ago</div>
        </div>
      </div>
      <p class="post-content">{{ post.content }}</p>
      <a class="btn btn-outline btn-sm" href="{% url 'post_detail' post.pk %}">View Post</a>
    </div>
    {% endfor %}
    {% endif %}
    {% if not users and not posts %}
    <div class="card empty-state"><i class="fa-solid fa-face-meh"></i><p>No results found for "{{ q }}"</p></div>
    {% endif %}
  {% endif %}
</div>
<script>
const csrfToken = "{{ csrf_token }}";
document.querySelectorAll(".follow-btn").forEach(btn => {
  btn.addEventListener("click", async () => {
    const un = btn.dataset.username;
    const res = await fetch(`/profile/${un}/follow/`, {method:"POST", headers:{"X-CSRFToken":csrfToken}});
    const data = await res.json();
    btn.textContent = data.following ? "Following" : "Follow";
    btn.classList.toggle("following", data.following);
  });
});
</script>
{% endblock %}
'''

# ─── templates/notifications.html ────────────────────────────────────────────
FILES["templates/notifications.html"] = r'''
{% extends "base.html" %}
{% block title %}Notifications — SocialHub{% endblock %}
{% block content %}
<div style="max-width:680px;margin:32px auto;padding:0 16px;">
  <div class="card">
    <div class="card-title" style="font-size:1.2rem;"><i class="fa-solid fa-bell"></i> Notifications</div>

    {% if recent_follows %}
    <div class="section-label">New Followers</div>
    {% for f in recent_follows %}
    <div class="notification-item">
      <div class="notif-icon notif-follow"><i class="fa-solid fa-user-plus"></i></div>
      <div>
        <span style="font-weight:600;"><a href="{% url 'profile' f.follower.username %}">{{ f.follower.get_full_name|default:f.follower.username }}</a></span>
        started following you
        <div style="color:var(--muted);font-size:.78rem;margin-top:2px;">{{ f.created_at|timesince }} ago</div>
      </div>
    </div>
    {% endfor %}
    {% endif %}

    {% if recent_likes %}
    <div class="section-label">Likes</div>
    {% for like in recent_likes %}
    <div class="notification-item">
      <div class="notif-icon notif-like"><i class="fa-solid fa-heart"></i></div>
      <div>
        <span style="font-weight:600;"><a href="{% url 'profile' like.user.username %}">{{ like.user.get_full_name|default:like.user.username }}</a></span>
        liked your <a href="{% url 'post_detail' like.post.pk %}" style="color:var(--accent);">post</a>
        <div style="color:var(--muted);font-size:.78rem;margin-top:2px;">{{ like.created_at|timesince }} ago</div>
      </div>
    </div>
    {% endfor %}
    {% endif %}

    {% if recent_comments %}
    <div class="section-label">Comments</div>
    {% for comment in recent_comments %}
    <div class="notification-item">
      <div class="notif-icon notif-comment"><i class="fa-solid fa-comment"></i></div>
      <div>
        <span style="font-weight:600;"><a href="{% url 'profile' comment.author.username %}">{{ comment.author.get_full_name|default:comment.author.username }}</a></span>
        commented on your <a href="{% url 'post_detail' comment.post.pk %}" style="color:var(--accent);">post</a>: "{{ comment.content|truncatechars:60 }}"
        <div style="color:var(--muted);font-size:.78rem;margin-top:2px;">{{ comment.created_at|timesince }} ago</div>
      </div>
    </div>
    {% endfor %}
    {% endif %}

    {% if not recent_likes and not recent_comments and not recent_follows %}
    <div class="empty-state"><i class="fa-regular fa-bell-slash"></i><p>No notifications yet.</p></div>
    {% endif %}
  </div>
</div>
{% endblock %}
'''

# ─── static/style.css (placeholder) ─────────────────────────────────────────
FILES["static/.gitkeep"] = ""
FILES["media/.gitkeep"] = ""
FILES["requirements.txt"] = "Django>=4.2\nPillow>=10.0\n"

# ─── README ──────────────────────────────────────────────────────────────────
FILES["README.md"] = """# SocialHub — Django Social Media Platform

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run migrations
python manage.py makemigrations core
python manage.py migrate

# 3. Create a superuser (optional, for admin panel)
python manage.py createsuperuser

# 4. Start the server
python manage.py runserver
```

Open http://127.0.0.1:8000 in your browser.

## Features
- User Registration & Login
- News Feed (posts from followed users + your own)
- Create posts with optional image upload
- Like / Unlike posts (AJAX, no page reload)
- Follow / Unfollow users (AJAX)
- Comments on posts
- User profiles with followers/following lists
- Edit profile (bio, avatar, website)
- Search people & posts
- Notifications (likes, comments, follows)
- Django Admin at /admin/

## Tech Stack
- Backend: Django 4.2 + SQLite
- Frontend: Vanilla HTML/CSS/JS
- Auth: Django built-in auth
- Media: Pillow for image uploads
"""

# ─────────────────────────────────────────────────────────────────────────────
def create_files():
    print("Creating project structure...")
    for path, content in FILES.items():
        full = os.path.join(BASE, path)
        os.makedirs(os.path.dirname(full), exist_ok=True) if os.path.dirname(full) else None
        with open(full, "w", encoding="utf-8") as f:
            f.write(textwrap.dedent(content) if path.endswith(".py") and path != "manage.py" else content)
        print(f"  ✓ {path}")

def run_setup():
    print(f"\nRunning Django setup in ./{BASE}/...")
    os.chdir(BASE)
    # makemigrations
    r = subprocess.run([sys.executable,"manage.py","makemigrations","core"], capture_output=True, text=True)
    print(r.stdout or r.stderr)
    # migrate
    r = subprocess.run([sys.executable,"manage.py","migrate"], capture_output=True, text=True)
    print(r.stdout or r.stderr)
    os.chdir("..")

if __name__ == "__main__":
    if os.path.exists(BASE):
        print(f"Folder '{BASE}' already exists. Delete it first or cd into it.")
        sys.exit(1)
    os.makedirs(BASE)
    create_files()
    run_setup()
    print("""
╔══════════════════════════════════════════════╗
║   ✅  SocialHub is ready!                    ║
║                                              ║
║   cd socialmedia                             ║
║   python manage.py runserver                 ║
║                                              ║
║   Open: http://127.0.0.1:8000               ║
╚══════════════════════════════════════════════╝
""")
