# SMS Alerts Setup Guide

## How to Enable SMS Budget Alerts

### 1. Get Twilio Account
1. Go to https://www.twilio.com/
2. Sign up for a free account
3. Verify your email and phone number

### 2. Get Your Twilio Credentials
1. Go to your Twilio Console Dashboard
2. Copy your **Account SID** and **Auth Token**
3. Get a **Twilio Phone Number** (or buy one)

### 3. Configure SMS for India
1. In Twilio Console, go to Phone Numbers
2. Make sure your number supports SMS
3. Configure geographic permissions for India if needed

### 4. Update .env File
Edit the `.env` file in your project root:

```
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_PHONE_NUMBER=+1234567890
```

### 5. Test SMS Alerts
1. Add an expense that exceeds your budget
2. You should receive an SMS alert on your registered phone number

## Important Notes
- The app automatically adds +91 prefix to Indian phone numbers
- SMS alerts are sent only for **high severity** budget alerts (when over budget)
- Make sure your Twilio account has sufficient balance for SMS
- SMS delivery may take 1-2 minutes depending on network conditions

## Troubleshooting
- If SMS not received, check Twilio logs in the console
- Verify phone number format in user registration
- Ensure Twilio account is not in trial mode (limited SMS)