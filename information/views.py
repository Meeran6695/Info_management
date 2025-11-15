from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate
from django.contrib import messages
from django.db.models import Q, Count
from django.core.paginator import Paginator
from .models import Information, Category, Tag, InformationMetadata
from .forms import InformationForm, InformationMetadataForm, SearchForm, UserRegistrationForm


def home(request):
    recent_info = Information.objects.filter(status='active').order_by('-created_at')[:5]
    categories = Category.objects.annotate(info_count=Count('information')).order_by('-info_count')[:5]
    total_info = Information.objects.count()
    active_info = Information.objects.filter(status='active').count()
    categories_count = Category.objects.count()
    context = {
        'recent_info': recent_info,
        'categories': categories,
        'total_info': total_info,
        'active_info': active_info,
        'categories_count': categories_count,
    }
    return render(request, 'information/home.html', context)


def information_list(request):
    search_form = SearchForm(request.GET)
    information_list = Information.objects.all()
    if search_form.is_valid():
        query = search_form.cleaned_data.get('query')
        category = search_form.cleaned_data.get('category')
        priority = search_form.cleaned_data.get('priority')
        status = search_form.cleaned_data.get('status')
        if query:
            information_list = information_list.filter(
                Q(title__icontains=query) |
                Q(description__icontains=query) |
                Q(content__icontains=query)
            )
        if category:
            information_list = information_list.filter(category=category)
        if priority:
            information_list = information_list.filter(priority=priority)
        if status:
            information_list = information_list.filter(status=status)
    order_by = request.GET.get('order_by', '-created_at')
    information_list = information_list.order_by(order_by)
    paginator = Paginator(information_list, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    context = {
        'page_obj': page_obj,
        'search_form': search_form,
        'order_by': order_by,
    }
    return render(request, 'information/information_list.html', context)


def information_detail(request, pk):
    information = get_object_or_404(Information, pk=pk)
    information.increment_access()
    related_info = Information.objects.filter(
        category=information.category
    ).exclude(pk=pk)[:5]
    context = {
        'information': information,
        'related_info': related_info,
    }
    return render(request, 'information/information_detail.html', context)


@login_required
def information_create(request):
    if request.method == 'POST':
        form = InformationForm(request.POST, request.FILES)
        metadata_form = InformationMetadataForm(request.POST)
        if form.is_valid():
            information = form.save(commit=False)
            information.created_by = request.user
            information.save()
            form.save_m2m()
            if metadata_form.is_valid():
                metadata = metadata_form.save(commit=False)
                metadata.information = information
                metadata.save()
            messages.success(request, 'Information created successfully!')
            return redirect('information_detail', pk=information.pk)
    else:
        form = InformationForm()
        metadata_form = InformationMetadataForm()
    context = {
        'form': form,
        'metadata_form': metadata_form,
        'title': 'Create New Information',
    }
    return render(request, 'information/information_form.html', context)


@login_required
def information_edit(request, pk):
    information = get_object_or_404(Information, pk=pk)
    if request.method == 'POST':
        form = InformationForm(request.POST, request.FILES, instance=information)
        metadata, created = InformationMetadata.objects.get_or_create(information=information)
        metadata_form = InformationMetadataForm(request.POST, instance=metadata)
        if form.is_valid() and metadata_form.is_valid():
            form.save()
            metadata_form.save()
            messages.success(request, 'Information updated successfully!')
            return redirect('information_detail', pk=information.pk)
    else:
        form = InformationForm(instance=information)
        metadata, created = InformationMetadata.objects.get_or_create(information=information)
        metadata_form = InformationMetadataForm(instance=metadata)
    context = {
        'form': form,
        'metadata_form': metadata_form,
        'information': information,
        'title': 'Edit Information',
    }
    return render(request, 'information/information_form.html', context)


@login_required
def information_delete(request, pk):
    information = get_object_or_404(Information, pk=pk)
    if request.method == 'POST':
        information.delete()
        messages.success(request, 'Information deleted successfully!')
        return redirect('information_list')
    context = {
        'information': information,
    }
    return render(request, 'information/information_confirm_delete.html', context)


def category_list(request):
    categories = Category.objects.annotate(
        info_count=Count('information')
    ).order_by('name')
    context = {
        'categories': categories,
    }
    return render(request, 'information/category_list.html', context)


def category_detail(request, pk):
    category = get_object_or_404(Category, pk=pk)
    information_list = Information.objects.filter(category=category).order_by('-created_at')
    paginator = Paginator(information_list, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    context = {
        'category': category,
        'page_obj': page_obj,
    }
    return render(request, 'information/category_detail.html', context)


def user_login(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            next_url = request.GET.get('next')
            if next_url:
                return redirect(next_url)
            return redirect('home')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'information/login.html')


def user_signup(request):
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}! You can now login.')
            return redirect('user_login')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'information/signup.html', {'form': form})


def user_logout(request):
    from django.contrib.auth import logout
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')
