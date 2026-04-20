#!/bin/bash

# CTFd-Whale passes the unique dynamic flag via the $FLAG environment variable
if [ -n "$FLAG" ]; then
    # Write the flag to the root directory (or wherever the challenge requires)
    echo "$FLAG" > /flag.txt
fi

# Clean up the environment variable so it can't be easily leaked via `env` or `printenv`
export FLAG="REDACTED"
unset FLAG

# Start the Flask web application using Gunicorn
# -w 4: Uses 4 worker processes
# -b 0.0.0.0:5000: Binds to port 5000 on all interfaces
exec gunicorn -w 4 -b 0.0.0.0:8080 app:app
