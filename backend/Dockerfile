FROM python:3.12-slim
WORKDIR /app
# Requirements are copied first so Docker can cache the install step.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
# Run as an ordinary user, not root.
USER 1000
EXPOSE 5000
CMD ["gunicorn", "-b", "0.0.0.0:5000", "-w", "2", "app:app"]
