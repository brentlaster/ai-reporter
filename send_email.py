#!/usr/bin/env python3
"""
Optional email notification script for AI Intelligence Briefing.
Uses SendGrid to send the briefing as an email.
"""

import os
import sys
from pathlib import Path
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Attachment, FileContent, FileName, FileType, Disposition
import base64


def send_briefing_email(briefing_path: str) -> bool:
    """Send the briefing via email using SendGrid."""
    
    # Get configuration from environment
    api_key = os.environ.get("SENDGRID_API_KEY")
    to_email = os.environ.get("EMAIL_TO")
    from_email = os.environ.get("EMAIL_FROM")
    
    if not all([api_key, to_email, from_email]):
        print("❌ Missing email configuration. Required env vars:")
        print("   - SENDGRID_API_KEY")
        print("   - EMAIL_TO")
        print("   - EMAIL_FROM")
        return False
    
    # Read the briefing
    briefing_file = Path(briefing_path)
    if not briefing_file.exists():
        print(f"❌ Briefing file not found: {briefing_path}")
        return False
    
    content = briefing_file.read_text()
    
    # Extract date from filename for subject
    date_str = briefing_file.stem.split("_")[-1]  # Gets YYYY-MM-DD
    
    # Create email
    message = Mail(
        from_email=from_email,
        to_emails=to_email,
        subject=f"📊 AI Intelligence Briefing - {date_str}",
        html_content=f"""
        <html>
        <body>
        <p>Your weekly AI Intelligence Briefing is ready.</p>
        <p>See the attached markdown file for the full briefing, or view it in the 
        <a href="https://github.com/YOUR_USERNAME/YOUR_REPO/blob/main/{briefing_path}">GitHub repository</a>.</p>
        <hr>
        <h2>Quick Preview</h2>
        <pre style="background: #f5f5f5; padding: 15px; font-size: 12px; overflow-x: auto;">
{content[:3000]}{'...' if len(content) > 3000 else ''}
        </pre>
        </body>
        </html>
        """
    )
    
    # Attach the full briefing
    encoded_content = base64.b64encode(content.encode()).decode()
    attachment = Attachment(
        FileContent(encoded_content),
        FileName(briefing_file.name),
        FileType("text/markdown"),
        Disposition("attachment")
    )
    message.attachment = attachment
    
    # Send
    try:
        sg = SendGridAPIClient(api_key)
        response = sg.send(message)
        print(f"✅ Email sent successfully (status: {response.status_code})")
        return True
    except Exception as e:
        print(f"❌ Failed to send email: {e}")
        return False


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python send_email.py <briefing_path>")
        sys.exit(1)
    
    success = send_briefing_email(sys.argv[1])
    sys.exit(0 if success else 1)
