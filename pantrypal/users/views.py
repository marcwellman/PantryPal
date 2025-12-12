from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import TemplateView
from django.contrib.auth import authenticate, login, logout
from users.forms import RegistrationForm
from users.forms import PalItemForm
from users.forms import UserForm
from.models import Pal
from recipes.models import Recipe
from feed.models import Post


class LoginView(TemplateView):
    template_name = 'users/login.html'
    
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('feed:feed')
        return render(request, self.template_name)
    
    def post(self, request):
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('feed:feed')
        return redirect('users:login')
    
class RegisterView(TemplateView):
    template_name = 'users/register.html'
    
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('feed:feed')
        return render(request, self.template_name)
    
    def post(self, request):
        form = RegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data['username']
            password = form.cleaned_data['password1']
            user = authenticate(username=username, password=password)
            login(request, user)
            user_profile = Pal(user=user)
            user_profile.save()
            user_profile.following.add(user_profile)
            return redirect('feed:feed')
        else:
            print(form.errors)
        for error in form.errors:
            print(error) 
        return redirect('users:register')
    
    
class LogoutView(TemplateView):
    
    def get(self, request):
        logout(request)
        return redirect('users:login')
    
    
class ProfileView(TemplateView):
    template_name = 'users/profile.html'

    def get(self, request):
        if not request.user.is_authenticated:
            return redirect('users:login')

        form = PalItemForm(instance=request.user.pal)
        uForm = UserForm(instance=request.user)

        # get this user's posts
        user_posts = Post.objects.filter(pal=request.user.pal).order_by('-id')

        context = {
            'form': form,
            'uForm': uForm,
            'user_posts': user_posts,
        }
        return render(request, self.template_name, context)

    def post(self, request):
        # ---------------------------
        # Handle DELETE button press
        # ---------------------------
        if "delete_post_id" in request.POST:
            post_id = request.POST.get("delete_post_id")
            post = get_object_or_404(Post, id=post_id, pal=request.user.pal)
            post.delete()
            return redirect('users:profile')

        # ---------------------------
        # Handle profile update
        # ---------------------------
        uForm = UserForm(request.POST, instance=request.user)
        form = PalItemForm(request.POST, instance=request.user.pal)

        if form.is_valid():
            form.save()
        if uForm.is_valid():
            uForm.save()

        return redirect('users:profile')
    
class FollowView(TemplateView):
    template_name = "users/follow.html"
    
    def get(self, request):
        follow_list = request.user.pal.following.all()
        
        # Exclude both followed users AND the user itself
        unfollowed_list = Pal.objects.exclude(
            pk__in=follow_list.values_list('pk', flat=True)
        ).exclude(pk=request.user.pal.pk)
        
        context = {'unfollowed_list': unfollowed_list, 'follow_list': follow_list}
        return render(request, self.template_name, context)

    
    
class AddFriendView(TemplateView):
    template_name = "users/follow.html"
    
    def get(self, request, pk):
        request.user.pal.following.add(Pal.objects.get(pk=pk))
        return redirect('users:follow')
    
    
class RemoveFriendView(TemplateView):
    
    def get(self, request, pk):
        pal1 = Pal.objects.get(pk=pk)
        if request.user.pal != pal1:
            request.user.pal.following.remove(pal1)
        return redirect('users:follow')
