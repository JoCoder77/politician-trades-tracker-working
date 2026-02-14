# U.S. Politician Stock Trade Tracker

A full-stack application to track and alert on U.S. House and Senate financial disclosure filings.

## Features
- **Hourly Monitoring**: Checks for new House filings using GitHub Actions.
- **Discord Alerts**: Sends formatted notifications to a Discord channel.
- **Database Storage**: Stores filings and politicians in Supabase (PostgreSQL).
- **FastAPI Backend**: API to query historical trades.
- **React Frontend**: (MVP) Dashboard to view trades.

## Setup

### Prerequisites
- Python 3.9+
- Node.js & npm
- Supabase Account
- Discord Webhook URL

### Backend Setup
1.  Navigate to `backend/`:
    ```bash
    cd backend
    ```
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
3.  Create a `.env` file (see `.env.example` if available) with:
    ```
    SUPABASE_URL=your_supabase_url
    SUPABASE_SERVICE_ROLE_KEY=your_service_role_key
    DISCORD_WEBHOOK_URL=your_discord_webhook_url
    ```
4.  Initialize Database:
    - Run the SQL in `schema.sql` in your Supabase SQL Editor.

### Frontend Setup
1.  Navigate to `frontend/`:
    ```bash
    cd frontend
    ```
2.  Install dependencies:
    ```bash
    npm install
    ```
3.  Run development server:
    ```bash
    npm run dev
    ```

### Automation (GitHub Actions)
The workflow is defined in `.github/workflows/ingest.yaml`.
Configure the following secrets in your GitHub Repository settings:
- `SUPABASE_URL`
- `SUPABASE_SERVICE_ROLE_KEY`
- `DISCORD_WEBHOOK_URL`

## Architecture
- **Ingestion**: `backend/ingest_house.py` fetches XML from the House Clerk, parses it, and inserts into Supabase. It then triggers Discord alerts via `backend/notifications.py`.
- **API**: `backend/main.py` is a FastAPI app for querying the data.
- **Database**: 2 tables: `politicians` and `trades`.
