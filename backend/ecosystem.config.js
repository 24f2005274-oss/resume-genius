module.exports = {
  apps : [{
    name   : "job_bender_api",
    script : "gunicorn",
    args   : "-k uvicorn.workers.UvicornWorker -w 4 app.main:app -b 0.0.0.0:8000",
    cwd    : "/home/ubuntu/job-bender-main/backend",
    interpreter: "/home/ubuntu/job-bender-main/backend/venv/bin/python",
  }]
}
