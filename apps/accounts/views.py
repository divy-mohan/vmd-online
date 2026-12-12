"""Authentication views routing internal staff to /workspace/ and clients to /portal/."""
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST


def login_view(request):
    if request.user.is_authenticated:
        return redirect("workspace_home" if request.user.is_internal_staff else "portal_home")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            next_url = request.POST.get("next") or request.GET.get("next")
            if next_url and next_url.startswith("/"):
                return redirect(next_url)
            return redirect("workspace_home" if user.is_internal_staff else "portal_home")
        messages.error(request, "Invalid username or password.")

    return render(
        request,
        "accounts/login.html",
        {
            "page_title": "Sign In | VMD Workspace & Client Portal",
            "meta_description": "Sign in to VMD Workspace or your dedicated Client & White-Label Partner Portal.",
            "next": request.GET.get("next", ""),
        },
    )


@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, "You have been signed out safely.")
    return redirect("home")
