module.exports = {
  apps : [{
    name   : "resume_genius_api",
    script : "gunicorn",
    args   : "-k uvicorn.workers.UvicornWorker -w 4 app.main:app -b 0.0.0.0:8000",
    cwd    : "/home/ubuntu/resume-genius/backend",
    interpreter: "/home/ubuntu/resume-genius/backend/venv/bin/python",
  }]
}
