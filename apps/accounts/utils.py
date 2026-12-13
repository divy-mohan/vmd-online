from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.utils.html import escape


def send_welcome_credentials_email(user, raw_password: str, login_url: str = "https://vmdonline.in/accounts/login/") -> bool:
    """Send welcome email with login link and credentials when a user account is created."""
    if not user.email or not raw_password:
        return False
    name = user.first_name or user.username
    role_label = user.get_role_display() if hasattr(user, "get_role_display") else "Team Member"
    subject = "Your VMD WorkOS Account Credentials"
    text_body = (
        f"Hello {name},\n\n"
        f"Your VMD WorkOS account ({role_label}) has been created.\n\n"
        f"Login URL: {login_url}\n"
        f"Username: {user.username}\n"
        f"Email: {user.email}\n"
        f"Password: {raw_password}\n\n"
        f"SECURITY NOTICE: Keep these credentials strictly confidential. Do not share your password with anyone, and change it immediately after your first login at /workspace/password/.\n\n"
        f"Regards,\nVMD Online Services\nhttps://vmdonline.in"
    )
    html_body = (
        "<div style='font-family:Inter,Arial,sans-serif;max-width:600px;margin:0 auto;background:#f8fafc;padding:16px;'>"
        "<div style='background:#ffffff;border-radius:14px;overflow:hidden;border:1px solid #e2e8f0;'>"
        "<div style='background:linear-gradient(135deg,#0f172a,#1e3a8a);padding:18px 22px;color:#ffffff;'>"
        "<div style='font-size:11px;letter-spacing:1.2px;text-transform:uppercase;opacity:0.8;'>VMD Online Services</div>"
        "<div style='font-size:18px;font-weight:700;margin-top:4px;'>Your VMD WorkOS Login Credentials</div>"
        "</div>"
        "<div style='padding:20px 22px;color:#0f172a;font-size:14px;line-height:1.6;'>"
        f"<p style='margin-top:0;'>Hello <strong>{escape(name)}</strong>,</p>"
        f"<p>Your account (<strong>{escape(role_label)}</strong>) is ready.</p>"
        "<div style='background:#f1f5f9;border-radius:10px;padding:12px 14px;margin:14px 0;font-size:13px;'>"
        f"<div><strong>Username:</strong> {escape(user.username)}</div>"
        f"<div><strong>Email:</strong> {escape(user.email)}</div>"
        f"<div><strong>Password:</strong> {escape(raw_password)}</div>"
        "</div>"
        f"<div style='text-align:center;margin:18px 0;'>"
        f"<a href='{login_url}' style='display:inline-block;background:#1d4ed8;color:#ffffff;text-decoration:none;font-weight:600;padding:11px 22px;border-radius:999px;'>"
        "Sign In to VMD WorkOS &rarr;</a></div>"
        "<p style='font-size:12px;color:#b91c1c;background:#fef2f2;border:1px solid #fecaca;border-radius:8px;padding:8px 10px;margin-bottom:0;'>"
        "<strong>Security Notice:</strong> Keep these credentials strictly confidential. Do not share your password with anyone, and change it immediately after your first login from <em>Workspace &rarr; Password</em>.</p>"
        "</div></div></div>"
    )
    try:
        msg = EmailMultiAlternatives(
            subject=subject,
            body=text_body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[user.email],
            reply_to=["vedmatawebdesigning@gmail.com"],
        )
        msg.attach_alternative(html_body, "text/html")
        msg.send(fail_silently=False)
        return True
    except Exception:
        return False
