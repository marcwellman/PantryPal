from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import TemplateView
from django.db.models import Q
from django.db.models import Exists, OuterRef


from .models import Post, Like
from users.models import Pal


class FeedView(TemplateView):
    template_name = 'feed/feed.html'
    
    def get(self, request):
        if not request.user.is_authenticated:
            return redirect('users:login')
        name = request.user.first_name
        friends = request.user.pal.following.all()
        my_pal = request.user.pal
        posts = Post.objects.filter(
            Q(pal=my_pal) | Q(pal__in=friends)
        ).annotate(
            user_liked=Exists(
                Like.objects.filter(pal=my_pal, post=OuterRef('pk'))
            )
        ).order_by('-id')
        follow_list = request.user.pal.following.all()
        unfollowed_list = Pal.objects.exclude(
            pk__in=follow_list.values_list('pk', flat=True)
        ).exclude(pk=request.user.pal.pk)
        context = {'name' : name, 'posts' : posts, 'unfollowed_list' : unfollowed_list}
        return render(request, self.template_name, context)
    
    def post(self, request):
        if not request.user.is_authenticated:
            return redirect('users:login')

        post_id = request.POST.get("like_post_id")
        if post_id:
            post = Post.objects.get(id=post_id)
            pal = request.user.pal

            existing_like = Like.objects.filter(pal=pal, post=post)

            if existing_like.exists():
                existing_like.delete()  # Unlike
            else:
                Like.objects.create(pal=pal, post=post)  # Like

        return redirect('feed:feed')

