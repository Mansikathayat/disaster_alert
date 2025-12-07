from django.core.mail import send_mail
from django.conf import settings

send_mail(
    subject="Test email from Django",
    message="If you see this in the console, email settings work.",
    from_email="yadav.parishram@gmail.com",
    recipient_list=["parishramyadav08@gmail.com", "mansikathayat16@gmail.com"],
    fail_silently=False,
)
