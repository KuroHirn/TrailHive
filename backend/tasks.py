from celery_worker import celery_app
from email import encoders
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
import smtplib
from flask import render_template
from models import db, User, Trek, Booking
from datetime import datetime, timedelta
import config


def send_email(to_address, subject, message, content='text', attachment=None):
    #function to send an email over smtp
    msg = MIMEMultipart()
    msg['To'] = to_address
    msg['From'] = config.MAIL_SENDER
    msg['Subject'] = subject

    if content == 'html':
        msg.attach(MIMEText(message, 'html'))
    else:
        msg.attach(MIMEText(message, 'plain'))

    if attachment:
        with open(attachment, 'rb') as a:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(a.read())
        encoders.encode_base64(part)
        part.add_header('Content-Disposition', f'attachment; filename={attachment}')
        msg.attach(part)

    s = smtplib.SMTP(host=config.MAIL_SERVER, port=config.MAIL_PORT)
    s.send_message(msg)
    s.quit()
    return True


@celery_app.task
def send_daily_reminders():
    #scheduled daily job to remind trekkers whose trek starts within 48 hours
    now = datetime.utcnow()
    soon = now + timedelta(hours=48)

    upcoming = []
    for booking in Booking.query.filter_by(status='Booked').all():
        if booking.trek.start_date >= now and booking.trek.start_date <= soon:
            upcoming.append(booking)

    for booking in upcoming:
        send_email(
            booking.user.email,
            'Trek Reminder',
            f'Dear {booking.user.name}, your trek "{booking.trek.name}" at {booking.trek.location} '
            f'starts on {booking.trek.start_date}. Please review packing instructions and be on time.'
        )
    return f'Reminders sent for {len(upcoming)} upcoming bookings.'


@celery_app.task
def send_monthly_report():
    #scheduled monthly job to email the admin last month's HTML report
    admin = User.query.filter_by(role='admin').first()
    if not admin:
        return 'No admin user found'

    #report covers the previous calendar month: last_month <= date < this_month
    now = datetime.utcnow()
    this_month = datetime.strptime(f'{now.year}-{now.month}-01', '%Y-%m-%d')
    if now.month == 1:
        last_month = datetime.strptime(f'{now.year - 1}-12-01', '%Y-%m-%d')
    else:
        last_month = datetime.strptime(f'{now.year}-{now.month - 1}-01', '%Y-%m-%d')

    #treks conducted are completed treks that ended in that month
    conducted = []
    for t in Trek.query.filter_by(status='Completed').all():
        if t.end_date >= last_month and t.end_date < this_month:
            conducted.append(t)

    participants = []   #ids of different users who completed one of those treks
    trek_summary = []
    for t in conducted:
        count = 0
        for b in t.bookings:
            if b.status == 'Completed':
                count += 1
                if b.user_id not in participants:
                    participants.append(b.user_id)
        trek_summary.append({'name': t.name, 'bookings': count})

    popular = sorted(trek_summary, key=lambda t: t['bookings'], reverse=True)  #most booked first

    html = render_template(
        'monthly_report.html',
        month_label=f'{last_month.month}/{last_month.year}',
        treks_conducted=len(conducted),
        participants=len(participants),
        popular=popular
    )
    send_email(admin.email, 'Monthly Trekking Report', html, content='html')
    return 'Monthly report sent to admin.'


@celery_app.task
def export_booking_history(user_id):
    #user triggered job to build a CSV of the user's booking history and email it
    user = User.query.get(user_id)
    bookings = Booking.query.filter_by(user_id=user_id).all()

    #file is written in the worker's current folder
    filepath = f'booking_history_{user_id}.csv'

    with open(filepath, 'w') as f:
        f.write('User ID,Trek Name,Location,Booking Status,Booking Date,Trek Start Date,Trek End Date\n')
        for b in bookings:
            f.write(f'{user_id},"{b.trek.name}","{b.trek.location}",{b.status},{b.booking_date.isoformat()},'
                    f'{b.trek.start_date.isoformat()},{b.trek.end_date.isoformat()}\n')

    html = render_template('export_report.html', user=user, bookings=bookings)
    send_email(user.email, 'Your Trekking History Export', html, content='html', attachment=filepath)

    return f'Booking history exported and emailed to {user.email}.'