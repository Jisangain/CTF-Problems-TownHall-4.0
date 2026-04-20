
FROM python:3.9-slim

RUN useradd -m ctf
WORKDIR /home/ctf

RUN pip install --no-cache-dir Flask gunicorn

COPY app.py .
COPY start.sh .
RUN chmod +x start.sh

RUN echo "FLAG{endgame_bypass_king_captures_illegally_abab}" > /flag.txt && chmod 444 /flag.txt

RUN chown -R root:ctf /home/ctf && chmod -R 750 /home/ctf

USER ctf

EXPOSE 8080

CMD ["./start.sh"]

