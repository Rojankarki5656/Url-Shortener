from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm
from django.http import HttpResponse
from django.utils import timezone
from .models import ShortURL
from .utils import generate_short_key
import qrcode
from io import BytesIO

def register_view(request):
    form = UserCreationForm(request.POST or None)
    if form.is_valid():
        user = form.save()
        login(request, user)
        return redirect('dashboard')
    return render(request, 'register.html', {'form': form})

def login_view(request):
    if request.method == "POST":
        user = authenticate(
            request,
            username=request.POST['username'],
            password=request.POST['password']
        )
        if user:
            login(request, user)
            return redirect('dashboard')
    return render(request, 'login.html')

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def dashboard(request):
    urls = ShortURL.objects.filter(user=request.user)
    return render(request, 'dashboard.html', {'urls': urls})

@login_required
def create_short_url(request):
    if request.method == "POST":
        original_url = request.POST['original_url']
        custom_key = request.POST.get('custom_key')
        expires_at = request.POST.get('expires_at')

        short_key = custom_key or generate_short_key()
        if ShortURL.objects.filter(short_key=short_key).exists():
            return HttpResponse("Short URL already exists")

        ShortURL.objects.create(
            user=request.user,
            original_url=original_url,
            short_key=short_key,
            expires_at=expires_at or None
        )
        return redirect('dashboard')

    return render(request, 'create.html')

@login_required
def delete_url(request, pk):
    url = get_object_or_404(ShortURL, pk=pk, user=request.user)
    url.delete()
    return redirect('dashboard')

def redirect_url(request, short_key):
    url = get_object_or_404(ShortURL, short_key=short_key)

    if url.is_expired():
        return HttpResponse("This link has expired")

    url.click_count += 1
    url.save()
    return redirect(url.original_url)

def qr_code(request, short_key):
    short_url = request.build_absolute_uri(f'/{short_key}')
    img = qrcode.make(short_url)
    buffer = BytesIO()
    img.save(buffer)
    return HttpResponse(buffer.getvalue(), content_type="image/png")
