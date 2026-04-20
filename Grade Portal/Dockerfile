FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

RUN useradd -m ctf
RUN chown -R ctf:ctf /app
USER ctf

CMD ["gunicorn", "-w", "1", "-b", "0.0.0.0:5000", "app:app"]
