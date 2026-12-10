from celery import shared_task
import logging
from django.core.mail import send_mail
from django.conf import settings

logger = logging.getLogger(__name__)

@shared_task
def send_email(email,name):
    subject = "Welcome"

    message = f"""
    Hello {name},

    Welcome.
    """
    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email],
    )



@shared_task
def employee_reg_email_send(first_name, last_name, email, designation, office_location, joining_date):

    name = f"{first_name} {last_name}"

    subject = "Welcome to Our Team!"

    message = f"""
Hi {name},

Welcome to our team!

We are delighted to have you join us. Here are your employment details:

Employee Name: {name}
Designation: {designation}
Office Location: {office_location}
Date of Joining: {joining_date}

We look forward to working with you and wish you a successful journey with us.

Best Regards,
HR Team
"""

    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email],
        fail_silently=False
    )