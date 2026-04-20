
FROM vulhub/php:8.1-backdoor

RUN echo "ctf{z3r0d1um_php_b4ckd00r_m4st3r}" > /flag.txt

RUN chmod 444 /flag.txt

RUN rm -rf /var/www/html/*
COPY src/ /var/www/html/

RUN chown -R www-data:www-data /var/www/html/
RUN chmod -R 755 /var/www/html/

EXPOSE 80
