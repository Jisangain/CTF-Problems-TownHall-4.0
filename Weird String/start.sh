#!/bin/bash

if [ -n "$FLAG" ]; then
    echo "$FLAG" > /flag.txt
fi

export FLAG="REDACTED"
unset FLAG

exec gunicorn -w 4 -b 0.0.0.0:8080 app:app
