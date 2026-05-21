# Resume Genius Backend

This is the backend for the Resume Genius AI career assistant.

## Local Development Setup

1.  **Create a virtual environment:**
    ```bash
    python -m venv venv
    ```

2.  **Activate the virtual environment:**
    ```bash
    source venv/bin/activate
    ```

3.  **Install the dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Create a `.env` file:**
    Copy the `.env.example` to `.env` and fill in your database credentials and a secret key.
    ```bash
    cp .env.example .env
    ```

5.  **Set up the PostgreSQL database:**
    Make sure you have PostgreSQL installed and running. Create a new database for the project.

6.  **Set up Redis:**
    Make sure you have Redis installed and running.

7.  **Run the database migrations (coming soon):**
    ```bash
    # alembic upgrade head
    ```

8.  **Run the development server:**
    ```bash
    uvicorn app.main:app --reload
    ```

## Production Deployment

### Using PM2

1.  Install PM2:
    ```bash
    npm install pm2 -g
    ```

2.  Start the application:
    ```bash
    pm2 start ecosystem.config.js
    ```

### Using Systemd

1.  Copy the `resume_genius.service` file to `/etc/systemd/system/`.
2.  Reload systemd: `systemctl daemon-reload`
3.  Start the service: `systemctl start resume_genius`
4.  Enable the service to start on boot: `systemctl enable resume_genius`

### Nginx Configuration

1.  Copy the `nginx.conf` to `/etc/nginx/sites-available/resume_genius`.
2.  Create a symbolic link to `sites-enabled`:
    ```bash
    ln -s /etc/nginx/sites-available/resume_genius /etc/nginx/sites-enabled
    ```
3.  Test the Nginx configuration: `nginx -t`
4.  Restart Nginx: `systemctl restart nginx`
