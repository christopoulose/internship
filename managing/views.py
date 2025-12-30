from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import authenticate, login, logout
from .models import Event, EventRegistration
from django.contrib.auth.models import User
from django.contrib import messages


def index(request):
    return render(request, 'index.html')


def event_list(request):
    events = Event.objects.all().order_by('date')
    return render(request, 'event_list.html', {
        'events': events
    })

def event_detail(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    registered = False

    if request.user.is_authenticated:
        registered = EventRegistration.objects.filter(
            user=request.user, event=event
        ).exists()

    return render(request, 'event_details.html', {
        'event': event,
        'registered': registered
    })


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)

            if user.is_superuser:
                return redirect('admin_dashboard')
            return redirect('events')

        else:
            messages.error(request, "Invalid username or password")

    return render(request, 'login.html')



def register_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm = request.POST.get("confirm")

        if password != confirm:
            messages.error(request, "Passwords do not match")
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('register')

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        login(request, user)
        return redirect('events')

    return render(request, 'register.html')



def logout_view(request):
    logout(request)
    return redirect('index')

def is_admin(user):
    return user.is_superuser


@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    total_events = Event.objects.count()
    total_registrations = EventRegistration.objects.count()
    events = Event.objects.all().order_by('-created_at')

    return render(request, 'admin_dashboard.html', {
        'total_events': total_events,
        'total_registrations': total_registrations,
        'events': events
    })


@login_required
@user_passes_test(is_admin)
def add_event(request):
    if request.method == "POST":
        Event.objects.create(
            title=request.POST.get('title'),
            location=request.POST.get('location'),
            description=request.POST.get('description'),
            date=request.POST.get('date'),
            time=request.POST.get('time'),
            capacity=request.POST.get('capacity'),
        )
        return redirect('admin_dashboard')

    return render(request, 'admin_add_event.html')

@login_required
@user_passes_test(is_admin)
def edit_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)

    if request.method == "POST":
        event.title = request.POST.get('title')
        event.location = request.POST.get('location')
        event.date = request.POST.get('date')
        event.time = request.POST.get('time')
        event.capacity = request.POST.get('capacity')
        event.description = request.POST.get('description')
        event.save()

        return redirect('admin_dashboard')

    return render(request, 'admin_edit_event.html', {
        'event': event
    })


@login_required
@user_passes_test(is_admin)
def delete_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    event.delete()
    return redirect('admin_dashboard')


from django.utils import timezone

@login_required
def book_event(request, event_id):
    event = get_object_or_404(Event, id=event_id)

    # Prevent duplicate registration
    if EventRegistration.objects.filter(user=request.user, event=event).exists():
        messages.warning(request, "You are already registered for this event.")
        return redirect('event_detail', event_id=event.id)

    # Capacity check
    total_registered = EventRegistration.objects.filter(event=event).count()
    if total_registered >= event.capacity:
        messages.error(request, "Event capacity is full.")
        return redirect('event_detail', event_id=event.id)

    # Save booking
    EventRegistration.objects.create(
        user=request.user,
        event=event
    )

   
    return redirect('event_detail', event_id=event.id)


def event_detail(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    registered = False

    if request.user.is_authenticated:
        registered = EventRegistration.objects.filter(
            user=request.user, event=event
        ).exists()

    return render(request, 'event_details.html', {
        'event': event,
        'registered': registered
    })


@login_required
def my_registrations(request):
    registrations = EventRegistration.objects.select_related('event')\
        .filter(user=request.user)\
        .order_by('-registered_on')

    return render(request, 'my_registrations.html', {
        'registrations': registrations
    })

@login_required
@user_passes_test(is_admin)
def admin_registrations(request):
    registrations = EventRegistration.objects.select_related(
        'event', 'user'
    ).order_by('-registered_on')

    return render(request, 'admin_registration.html', {
        'registrations': registrations
    })
