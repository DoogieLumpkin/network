from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    # users can follow each other
    followers = models.ManyToManyField("self", blank=True, symmetrical=False, related_name="following")
    
    def __str__(self):
        return self.username

class Post(models.Model):
    # who wrote the post
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="posts")
    # the text content
    content = models.TextField()
    # when it was created
    timestamp = models.DateTimeField(auto_now_add=True)
    # who liked this post
    likes = models.ManyToManyField(User, blank=True, related_name="liked_posts")
    
    def __str__(self):
        return f"{self.user.username}: {self.content[:50]}"
    
    def like_count(self):
        return self.likes.count()
    
    def serialized(self):
        # return post as dictionary for javascript
        return {
            "id": self.id,
            "user": self.user.username,
            "content": self.content,
            "timestamp": self.timestamp.strftime("%b %d %Y, %I:%M %p"),
            "likes": self.like_count(),
            "liked_by_user": False  # we will fill this later
        }
