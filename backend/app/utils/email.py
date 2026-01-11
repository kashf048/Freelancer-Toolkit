"""
Email utility for sending emails
In production, integrate with actual email service like SendGrid, Mailgun, or SMTP
"""
import os
from datetime import datetime


class EmailService:
    """Email service for sending emails"""
    
    def __init__(self, app=None):
        self.mail_server = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
        self.mail_port = int(os.getenv('MAIL_PORT', 587))
        self.mail_username = os.getenv('MAIL_USERNAME', '')
        self.mail_password = os.getenv('MAIL_PASSWORD', '')
        self.mail_from = os.getenv('MAIL_FROM', 'noreply@freelancertoolkit.com')
        self.enabled = bool(self.mail_username and self.mail_password)
    
    def send_email(self, to_email, subject, html_content, text_content=None):
        """
        Send an email
        Returns: (success, message)
        """
        if not self.enabled:
            # Log the email attempt for development
            print(f"[EMAIL] Would send to: {to_email}")
            print(f"[EMAIL] Subject: {subject}")
            print(f"[EMAIL] Content: {text_content or html_content[:100]}...")
            return True, "Email logged (sending disabled in development)"
        
        try:
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart
            
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.mail_from
            msg['To'] = to_email
            
            if text_content:
                msg.attach(MIMEText(text_content, 'plain'))
            msg.attach(MIMEText(html_content, 'html'))
            
            with smtplib.SMTP(self.mail_server, self.mail_port) as server:
                server.starttls()
                server.login(self.mail_username, self.mail_password)
                server.send_message(msg)
            
            return True, "Email sent successfully"
        except Exception as e:
            return False, str(e)
    
    def send_invoice_email(self, to_email, invoice_data, user_data):
        """Send invoice email to client"""
        subject = f"Invoice {invoice_data.get('number', '')} from {user_data.get('companyName', 'Freelancer')}"
        
        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <h2>Invoice {invoice_data.get('number', '')}</h2>
            <p>Dear {invoice_data.get('clientName', 'Client')},</p>
            <p>Please find attached your invoice for services rendered.</p>
            <div style="background: #f5f5f5; padding: 20px; border-radius: 8px; margin: 20px 0;">
                <p><strong>Invoice Number:</strong> {invoice_data.get('number', '')}</p>
                <p><strong>Amount Due:</strong> ${invoice_data.get('total', 0):,.2f}</p>
                <p><strong>Due Date:</strong> {invoice_data.get('dueDate', 'N/A')}</p>
            </div>
            <p>If you have any questions, please don't hesitate to contact us.</p>
            <p>Best regards,<br>{user_data.get('firstName', '')} {user_data.get('lastName', '')}</p>
            <hr style="margin-top: 30px;">
            <p style="font-size: 12px; color: #666;">{invoice_data.get('footer', 'Thank you for your business!')}</p>
        </body>
        </html>
        """
        
        text_content = f"""
Invoice {invoice_data.get('number', '')}

Dear {invoice_data.get('clientName', 'Client')},

Please find your invoice for services rendered.

Invoice Number: {invoice_data.get('number', '')}
Amount Due: ${invoice_data.get('total', 0):,.2f}
Due Date: {invoice_data.get('dueDate', 'N/A')}

Best regards,
{user_data.get('firstName', '')} {user_data.get('lastName', '')}
        """
        
        return self.send_email(to_email, subject, html_content, text_content)
    
    def send_password_reset_email(self, to_email, reset_token, user_name):
        """Send password reset email"""
        reset_link = f"{os.getenv('FRONTEND_URL', 'http://localhost:5173')}/reset-password?token={reset_token}"
        subject = "Reset Your Password - Freelancer Toolkit"
        
        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <h2>Password Reset Request</h2>
            <p>Hi {user_name},</p>
            <p>We received a request to reset your password. Click the button below to create a new password:</p>
            <div style="text-align: center; margin: 30px 0;">
                <a href="{reset_link}" style="background: #3b82f6; color: white; padding: 12px 24px; text-decoration: none; border-radius: 6px;">Reset Password</a>
            </div>
            <p>This link will expire in 24 hours.</p>
            <p>If you didn't request this, you can safely ignore this email.</p>
            <hr style="margin-top: 30px;">
            <p style="font-size: 12px; color: #666;">Freelancer Toolkit</p>
        </body>
        </html>
        """
        
        return self.send_email(to_email, subject, html_content)
    
    def send_welcome_email(self, to_email, user_name):
        """Send welcome email to new users"""
        subject = "Welcome to Freelancer Toolkit!"
        
        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <h2>Welcome to Freelancer Toolkit!</h2>
            <p>Hi {user_name},</p>
            <p>Thank you for joining Freelancer Toolkit. We're excited to help you manage your freelance business more efficiently.</p>
            <p>Here's what you can do:</p>
            <ul>
                <li>Manage your clients and projects</li>
                <li>Create and send professional invoices</li>
                <li>Generate documents and proposals</li>
                <li>Track your time and earnings</li>
            </ul>
            <p>Get started now and take your freelance business to the next level!</p>
            <hr style="margin-top: 30px;">
            <p style="font-size: 12px; color: #666;">Freelancer Toolkit Team</p>
        </body>
        </html>
        """
        
        return self.send_email(to_email, subject, html_content)
    
    def send_payment_received_email(self, to_email, invoice_data, amount):
        """Send payment received notification"""
        subject = f"Payment Received - Invoice {invoice_data.get('number', '')}"
        
        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
            <h2>Payment Received</h2>
            <p>Great news! We've received a payment for Invoice {invoice_data.get('number', '')}.</p>
            <div style="background: #dcfce7; padding: 20px; border-radius: 8px; margin: 20px 0;">
                <p><strong>Amount Received:</strong> ${amount:,.2f}</p>
                <p><strong>Invoice:</strong> {invoice_data.get('number', '')}</p>
                <p><strong>Client:</strong> {invoice_data.get('clientName', '')}</p>
            </div>
            <hr style="margin-top: 30px;">
            <p style="font-size: 12px; color: #666;">Freelancer Toolkit</p>
        </body>
        </html>
        """
        
        return self.send_email(to_email, subject, html_content)


# Global email service instance
email_service = EmailService()
