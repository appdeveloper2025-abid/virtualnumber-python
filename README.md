# Virtual Phone Number Web App

A Python-based web application for creating and managing virtual phone numbers with real SMS functionality.

## Features

- Browse available virtual phone numbers
- Purchase and activate virtual numbers
- Receive real SMS messages
- Auto-refresh message inbox
- Clean, professional UI

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Get Twilio credentials:
   - Sign up at https://www.twilio.com
   - Get your Account SID and Auth Token from the console
   - Set environment variables:
   
   **Windows:**
   ```cmd
   set TWILIO_ACCOUNT_SID=your_account_sid
   set TWILIO_AUTH_TOKEN=your_auth_token
   ```
   
   **Linux/Mac:**
   ```bash
   export TWILIO_ACCOUNT_SID=your_account_sid
   export TWILIO_AUTH_TOKEN=your_auth_token
   ```

3. Run the application:
```bash
python app.py
```

4. Open browser and navigate to: `http://localhost:5000`

## How It Works

1. Click "Load Available Numbers" to see available virtual phone numbers
2. Select and purchase a number
3. Your number is now active and can receive SMS
4. Send a text message to your virtual number from any phone
5. Messages appear automatically in the web interface

## Important Notes

- Twilio trial accounts have limitations (verified numbers only)
- Virtual numbers cost money (check Twilio pricing)
- For production, use ngrok or deploy to expose webhook URL
- Database is SQLite (stored locally)

## Webhook Setup for Production

For receiving SMS in production, you need a public URL:

1. Use ngrok: `ngrok http 5000`
2. Update Twilio webhook URL to your ngrok URL + `/sms_webhook`
3. Or deploy to a cloud platform (Heroku, AWS, etc.)
