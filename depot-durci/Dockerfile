# Secret "ca" optionnel : certificat d un proxy d entreprise (docker build --secret id=ca,src=...)
FROM python:3.12-alpine
WORKDIR /app
COPY requirements.txt .
RUN --mount=type=secret,id=ca [ ! -s /run/secrets/ca ] || export PIP_CERT=/run/secrets/ca; pip install --no-cache-dir -r requirements.txt && pip uninstall -y pip
COPY app.py .
RUN adduser -D -u 10001 appli
USER 10001
EXPOSE 5000
HEALTHCHECK CMD ["python", "-c", "import urllib.request as u; u.urlopen('http://127.0.0.1:5000/sante')"]
CMD ["gunicorn", "-b", "0.0.0.0:5000", "app:creer_app()"]
