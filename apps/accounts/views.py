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
        from django.contrib.auth import get_user_model
        from django.db.models import Q
        User = get_user_model()
        first_user = User.objects.filter(
            Q(username__iexact=username) | Q(email__iexact=username),
            last_login__isnull=True,
            is_active=True,
        ).first()
        if first_user and first_user.email:
            import secrets
            from django.conf import settings
            from django.core.mail import EmailMultiAlternatives
            from django.utils.html import escape
            otp = f"{secrets.randbelow(900000) + 100000}"
            request.session["first_login_uid"] = str(first_user.id)
            request.session["first_login_otp"] = otp
            uname = first_user.first_name or first_user.username
            otp_html = (
                "<div style='font-family:Inter,Arial,sans-serif;max-width:520px;margin:0 auto;background:#f8fafc;padding:16px;'>"
                "<div style='background:#ffffff;border-radius:14px;overflow:hidden;border:1px solid #e2e8f0;'>"
                "<div style='background:linear-gradient(135deg,#0f172a,#1e3a8a);padding:18px 22px;color:#ffffff;'>"
                "<div style='font-size:11px;letter-spacing:1.2px;text-transform:uppercase;opacity:0.8;'>VMD Online Services</div>"
                "<div style='font-size:18px;font-weight:700;margin-top:4px;'>Account Verification Code</div></div>"
                "<div style='padding:22px;color:#0f172a;font-size:14px;line-height:1.6;'>"
                f"<p style='margin-top:0;'>Hello <strong>{escape(uname)}</strong>,</p>"
                "<p>Use the verification code below to complete your first-time sign-in and set your permanent password:</p>"
                f"<div style='background:#eff6ff;border:1px solid #bfdbfe;border-radius:10px;padding:14px;text-align:center;font-size:26px;font-weight:700;letter-spacing:6px;color:#1e3a8a;margin:16px 0;'>{otp}</div>"
                "<p style='font-size:12px;color:#64748b;margin-bottom:0;'>If you did not request this, you can safely ignore this email.</p>"
                "</div></div></div>"
            )
            msg = EmailMultiAlternatives(
                subject="VMD WorkOS Verification Code",
                body=f"Hello {uname},\n\nYour VMD WorkOS verification code is: {otp}\n\nEnter this code to set your permanent password.",
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[first_user.email],
                reply_to=["vedmatawebdesigning@gmail.com"],
            )
            msg.attach_alternative(otp_html, "text/html")
            msg.send(fail_silently=True)
            messages.info(request, f"First-time login detected! A 6-digit OTP has been sent to {first_user.email}.")
            return redirect("first_login_otp")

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


def first_login_otp_view(request):
    """Verify 6-digit OTP on first login and let the user set their permanent password."""
    uid = request.session.get("first_login_uid")
    expected_otp = request.session.get("first_login_otp")
    if not uid or not expected_otp:
        return redirect("login")

    from django.contrib.auth import get_user_model
    User = get_user_model()
    user = User.objects.filter(id=uid, is_active=True).first()
    if not user:
        return redirect("login")

    if request.method == "POST":
        otp = (request.POST.get("otp") or "").strip()
        new_pw = request.POST.get("new_password") or ""
        confirm_pw = request.POST.get("confirm_password") or ""
        if otp != expected_otp:
            messages.error(request, "Invalid OTP. Please check your email and try again.")
        elif len(new_pw) < 8:
            messages.error(request, "Password must be at least 8 characters.")
        elif new_pw != confirm_pw:
            messages.error(request, "Passwords do not match.")
        else:
            user.set_password(new_pw)
            user.save(update_fields=["password"])
            request.session.pop("first_login_uid", None)
            request.session.pop("first_login_otp", None)
            login(request, user, backend="apps.accounts.backends.MultiFieldAuthBackend")
            messages.success(request, "Password set successfully! Welcome to VMD WorkOS.")
            return redirect("workspace_home" if user.is_internal_staff else "portal_home")

    return render(
        request,
        "accounts/first_login.html",
        {"page_title": "Verify OTP & Set Password | VMD WorkOS", "target_email": user.email},
    )
