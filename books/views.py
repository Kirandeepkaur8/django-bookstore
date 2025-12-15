from django.shortcuts import render, redirect, get_object_or_404
from .models import Book
from .forms import BookForm, RegisterForm
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages

# Home page
def home(request):
    books = Book.objects.all()
    return render(request, 'books/home.html', {'books': books})

# Book detail page
def book_detail(request, id):
    book = get_object_or_404(Book, id=id)
    return render(request, 'books/detail.html', {'book': book})

# Add book
@login_required
def add_book(request):
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save(commit=False)
            book.user = request.user
            book.save()
            messages.success(request, "Book added successfully!")
            return redirect('home')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = BookForm()
    return render(request, 'books/add_book.html', {'form': form})

# Edit book
@login_required
def edit_book(request, id):
    book = get_object_or_404(Book, id=id)
    if book.user != request.user:
        messages.error(request, "You are not authorized to edit this book.")
        return redirect('home')
    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, "Book updated successfully!")
            return redirect('book_detail', id=id)
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = BookForm(instance=book)
    return render(request, 'books/edit_book.html', {'form': form})

# Delete book
@login_required
def delete_book(request, id):
    book = get_object_or_404(Book, id=id)
    if book.user != request.user:
        messages.error(request, "You are not authorized to delete this book.")
        return redirect('home')
    if request.method == 'POST':
        book.delete()
        messages.success(request, "Book deleted successfully!")
        return redirect('home')
    return render(request, 'books/delete_book.html', {'book': book})

# User registration
def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Registration successful! You can now log in.")
            return redirect('login')
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = RegisterForm()
    return render(request, 'books/register.html', {'form': form})

# User login
def login(request):
    error = None
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '').strip()
        user = authenticate(request, username=username, password=password)
        if user is not None:
            auth_login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect('home')
        else:
            error = "Invalid username or password"
    return render(request, 'books/login.html', {'error': error})

# User logout
@login_required
def logout(request):
    auth_logout(request)
    messages.success(request, "Logged out successfully!")
    return redirect('home')
