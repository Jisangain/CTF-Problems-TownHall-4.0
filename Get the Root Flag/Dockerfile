
FROM php:8.1-apache

RUN apt-get update && \
    apt-get install -y python3 && \
    rm -rf /var/lib/apt/lists/*

RUN mkdir -p /var/www/html/uploads && \
    chown -R www-data:www-data /var/www/html/uploads && \
    chmod 755 /var/www/html/uploads

RUN chmod u+s /usr/bin/python3

RUN echo "ctf{pYth0n_5u1d_sh3ll_m4st3r}" > /root/flag.txt && \
    chown root:root /root/flag.txt && \
    chmod 400 /root/flag.txt

COPY src/ /var/www/html/

EXPOSE 80
