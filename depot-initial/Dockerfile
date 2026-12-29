# Secret "ca" optionnel : certificat d un proxy d entreprise (docker build --secret id=ca,src=...)
FROM python:3.8-slim-buster
WORKDIR /app
COPY . .
RUN --mount=type=secret,id=ca [ ! -s /run/secrets/ca ] || export PIP_CERT=/run/secrets/ca; pip install --no-cache-dir -r requirements.txt
CMD ["python", "app.py"]
