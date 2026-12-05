"""HTML and plain-text templates for Modo Up platform emails."""

from services.email_service import safe_html

PRIMARY = "#4263EB"
PURPLE = "#845EF7"
VIOLET = "#B197FC"
BACKGROUND = "#F1F3F9"
TEXT = "#212529"


def _layout(title: str, body_html: str, footer_html: str = "") -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{safe_html(title)}</title>
</head>
<body style="margin:0;padding:0;background:{BACKGROUND};font-family:Inter,Arial,sans-serif;color:{TEXT};">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{BACKGROUND};padding:24px 12px;">
    <tr>
      <td align="center">
        <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:600px;background:#ffffff;border-radius:16px;overflow:hidden;box-shadow:0 8px 24px rgba(66,99,235,.08);">
          <tr>
            <td style="padding:24px 28px;background:linear-gradient(135deg,{PRIMARY},{PURPLE});color:#ffffff;">
              <div style="font-size:20px;font-weight:700;letter-spacing:.2px;">MODO UP</div>
              <div style="font-size:13px;opacity:.9;margin-top:4px;">Learn. Level up. Build.</div>
            </td>
          </tr>
          <tr>
            <td style="padding:28px;">
              {body_html}
            </td>
          </tr>
          <tr>
            <td style="padding:18px 28px;background:{BACKGROUND};font-size:12px;color:#495057;">
              {footer_html or "You are receiving this because you have an account on MODO UP."}
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>"""


def welcome_email(full_name: str) -> dict[str, str]:
    name = safe_html(full_name or "Learner")
    subject = "Welcome to MODO UP"
    text = (
        f"Hi {full_name or 'Learner'},\n\n"
        "Welcome to MODO UP. Your learning journey starts now.\n\n"
        "Explore the realms, complete lessons, earn XP and unlock achievements "
        "as you build real skills.\n\n"
        "You can manage your account and communication preferences in Settings.\n\n"
        "Modo Up team"
    )
    body = f"""
<h1 style="font-size:24px;margin:0 0 12px;color:{TEXT};">Welcome to MODO UP</h1>
<p style="font-size:16px;line-height:1.6;margin:0 0 16px;">Hi {name},</p>
<p style="font-size:16px;line-height:1.6;margin:0 0 16px;">
  Your learning journey starts now. Explore the realms, complete lessons, earn XP
  and unlock achievements as you build real skills.
</p>
<p style="font-size:16px;line-height:1.6;margin:0 0 20px;">
  You can manage your account and communication preferences any time in Settings.
</p>
<a href="#" style="display:inline-block;padding:12px 18px;border-radius:10px;background:{PRIMARY};color:#ffffff;text-decoration:none;font-weight:600;">Start learning</a>
"""
    html_content = _layout(subject, body)
    return {"subject": subject, "text": text, "html": html_content}


def lesson_completed_email(full_name: str, lesson_title: str, xp_reward: int) -> dict[str, str]:
    name = safe_html(full_name or "Learner")
    title = safe_html(lesson_title or "a lesson")
    subject = "Lesson completed on MODO UP"
    text = (
        f"Hi {full_name or 'Learner'},\n\n"
        f"You completed '{lesson_title}'. "
        f"You earned {xp_reward} XP.\n\n"
        "Keep going and unlock your next milestone."
    )
    body = f"""
<h1 style="font-size:22px;margin:0 0 12px;color:{TEXT};">Lesson completed</h1>
<p style="font-size:16px;line-height:1.6;margin:0 0 12px;">Hi {name},</p>
<p style="font-size:16px;line-height:1.6;margin:0 0 12px;">
  You completed <strong>{title}</strong> and earned <strong>{xp_reward} XP</strong>.
</p>
<p style="font-size:16px;line-height:1.6;margin:0 0 16px;">Keep going and unlock your next milestone.</p>
"""
    return {"subject": subject, "text": text, "html": _layout(subject, body)}


def achievement_email(full_name: str, badge_name: str, badge_description: str) -> dict[str, str]:
    name = safe_html(full_name or "Learner")
    badge = safe_html(badge_name or "Achievement")
    description = safe_html(badge_description or "")
    subject = f"Achievement unlocked: {badge_name}"
    text = (
        f"Hi {full_name or 'Learner'},\n\n"
        f"You unlocked '{badge_name}'.\n"
        f"{badge_description}\n\n"
        "Well done."
    )
    body = f"""
<h1 style="font-size:22px;margin:0 0 12px;color:{TEXT};">Achievement unlocked</h1>
<p style="font-size:16px;line-height:1.6;margin:0 0 12px;">Hi {name},</p>
<p style="font-size:16px;line-height:1.6;margin:0 0 8px;">You unlocked <strong>{badge}</strong>.</p>
<p style="font-size:15px;line-height:1.6;margin:0 0 16px;color:#495057;">{description}</p>
<p style="font-size:16px;line-height:1.6;margin:0;">Well done.</p>
"""
    return {"subject": subject, "text": text, "html": _layout(subject, body)}


def milestone_email(full_name: str, level: int) -> dict[str, str]:
    name = safe_html(full_name or "Learner")
    subject = f"You reached Level {level} on MODO UP"
    text = (
        f"Hi {full_name or 'Learner'},\n\n"
        f"You reached Level {level}. Keep learning to unlock more.\n"
    )
    body = f"""
<h1 style="font-size:22px;margin:0 0 12px;color:{TEXT};">New level reached</h1>
<p style="font-size:16px;line-height:1.6;margin:0 0 12px;">Hi {name},</p>
<p style="font-size:16px;line-height:1.6;margin:0 0 16px;">You reached <strong>Level {level}</strong>. Keep learning to unlock more.</p>
"""
    return {"subject": subject, "text": text, "html": _layout(subject, body)}


def announcement_email(subject: str, content: str, unsubscribe_url: str) -> dict[str, str]:
    safe_subject = safe_html(subject or "MODO UP announcement")
    safe_content = safe_html(content or "")
    content_html = safe_content.replace("\n", "<br>")
    text = f"{subject}\n\n{content}\n\nUnsubscribe: {unsubscribe_url}"
    body = f"""
<h1 style="font-size:22px;margin:0 0 12px;color:{TEXT};">{safe_subject}</h1>
<p style="font-size:16px;line-height:1.6;margin:0 0 16px;white-space:pre-line;">{safe_content}</p>
"""
    footer = (
        "You opted in to MODO UP announcements. "
        f'<a href="{safe_html(unsubscribe_url)}" style="color:{PRIMARY};">Unsubscribe</a>'
    )
    html_content = _layout(subject, body, footer)
    return {"subject": subject, "text": text, "html": html_content}


def security_notice_email(full_name: str, event: str) -> dict[str, str]:
    name = safe_html(full_name or "Learner")
    safe_event = safe_html(event or "account security event")
    subject = "MODO UP security notice"
    text = (
        f"Hi {full_name or 'Learner'},\n\n"
        f"We are letting you know about an account security event: {event}.\n\n"
        "If you did not expect this, review your account settings and contact support.\n"
        "No passwords or recovery codes are included in this email."
    )
    body = f"""
<h1 style="font-size:22px;margin:0 0 12px;color:{TEXT};">Security notice</h1>
<p style="font-size:16px;line-height:1.6;margin:0 0 12px;">Hi {name},</p>
<p style="font-size:16px;line-height:1.6;margin:0 0 12px;">
  We are letting you know about an account security event: {safe_event}.
</p>
<p style="font-size:16px;line-height:1.6;margin:0 0 12px;">
  If you did not expect this, review your account settings and contact support.
</p>
<p style="font-size:13px;line-height:1.6;margin:0;color:#6c757d;">
  No passwords, recovery codes, session tokens or private authentication details are included in this email.
</p>
"""
    return {"subject": subject, "text": text, "html": _layout(subject, body)}

def verification_email(full_name: str, link: str) -> dict[str, str]:
    name = safe_html(full_name or "Learner")
    safe_link = safe_html(link)
    subject = "Verify your MODO UP email address"
    text = (
        f"Hi {full_name or 'Learner'},\n\n"
        "Thanks for creating a MODO UP account. Please verify your email by "
        f"opening this link:\n{link}\n\n"
        "The link expires in 24 hours. If you did not create an account, you "
        "can ignore this email.\n\n"
        "Modo Up team"
    )
    body = f"""
<h1 style="font-size:24px;margin:0 0 12px;color:{TEXT};">Verify your email</h1>
<p style="font-size:16px;line-height:1.6;margin:0 0 16px;">Hi {name},</p>
<p style="font-size:16px;line-height:1.6;margin:0 0 16px;">
  Thanks for creating a MODO UP account. Click the button below to verify your
  email address.
</p>
<a href="{safe_link}" style="display:inline-block;padding:12px 18px;border-radius:10px;background:{PRIMARY};color:#ffffff;text-decoration:none;font-weight:600;">Verify email</a>
<p style="font-size:13px;line-height:1.6;margin:16px 0 0;color:#6c757d;">
  Or copy and paste this link into your browser:<br>{safe_link}
</p>
<p style="font-size:13px;line-height:1.6;margin:12px 0 0;color:#6c757d;">
  This link expires in 24 hours.
</p>
"""
    html_content = _layout(subject, body)
    return {"subject": subject, "text": text, "html": html_content}


def password_reset_email(full_name: str, link: str) -> dict[str, str]:
    name = safe_html(full_name or "Learner")
    safe_link = safe_html(link)
    subject = "Reset your MODO UP password"
    text = (
        f"Hi {full_name or 'Learner'},\n\n"
        "We received a request to reset your password. Open this link to choose "
        f"a new password:\n{link}\n\n"
        "The link expires in 1 hour and can only be used once. If you did not "
        "request this, you can ignore this email.\n\n"
        "Modo Up team"
    )
    body = f"""
<h1 style="font-size:24px;margin:0 0 12px;color:{TEXT};">Reset your password</h1>
<p style="font-size:16px;line-height:1.6;margin:0 0 16px;">Hi {name},</p>
<p style="font-size:16px;line-height:1.6;margin:0 0 16px;">
  We received a request to reset your password. Click the button below to choose
  a new password.
</p>
<a href="{safe_link}" style="display:inline-block;padding:12px 18px;border-radius:10px;background:{PRIMARY};color:#ffffff;text-decoration:none;font-weight:600;">Reset password</a>
<p style="font-size:13px;line-height:1.6;margin:16px 0 0;color:#6c757d;">
  Or copy and paste this link into your browser:<br>{safe_link}
</p>
<p style="font-size:13px;line-height:1.6;margin:12px 0 0;color:#6c757d;">
  This link expires in 1 hour and can only be used once.
</p>
"""
    html_content = _layout(subject, body)
    return {"subject": subject, "text": text, "html": html_content}
