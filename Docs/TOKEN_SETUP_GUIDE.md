# Token Setup Guide

This guide explains how to obtain the necessary API credentials for the Napkin2iReal Lab.

## 1. Telegram Bot Token
1. Open Telegram and search for `@BotFather`.
2. Send the command `/newbot`.
3. Follow the instructions to name your bot (e.g., `Napkin2iReal_Lab_Bot`).
4. Copy the **HTTP API Token** provided.
5. Paste it into `.env` as `TELEGRAM_BOT_TOKEN`.

## 2. Gemini API Key (Google AI Studio)
1. Go to [Google AI Studio](https://aistudio.google.com/app/apikey).
2. Click **Create API Key**.
3. Select your project (or create a new one).
4. Copy the key.
5. Paste it into `.env` as `GEMINI_API_KEY`.

## 3. Google Application Credentials (Vertex AI & Drive/Sheets)
*Note: If you already have a `client_secrets.json`, place it in the root folder.*

1. Go to the [Google Cloud Console](https://console.cloud.google.com/).
2. Create a new project or select an existing one.
3. Enable the following APIs:
    *   **Vertex AI API**
    *   **Google Drive API**
    *   **Google Sheets API**
4. Go to **IAM & Admin** > **Service Accounts**.
5. Create a Service Account (e.g., `napkin-lab-sa`).
6. Grant it the `Editor` role (or specific roles for Vertex/Drive).
7. Click the Service Account > **Keys** > **Add Key** > **Create new key** (JSON).
8. Save the file as `client_secrets.json` in the `Napkin2iReal-App` folder.

## 4. Supabase Credentials
1. Go to [Supabase](https://supabase.com/) and create a new project.
2. In the dashboard, go to **Settings** > **API**.
3. Copy the **Project URL** -> `.env` `SUPABASE_URL`.
4. Copy the **anon / public** key -> `.env` `SUPABASE_KEY`.

## 5. Razorpay (Future)
*Leave as placeholder for now.*
