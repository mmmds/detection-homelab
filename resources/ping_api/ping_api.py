from flask import Flask, request, jsonify, Response
import subprocess
import socket
import os
import logging


logging.basicConfig(level=logging.INFO)
app = Flask(__name__)


@app.route("/")
def index():
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Management API</title>
    </head>
    <body>
        <h1>Management API</h1>
        <p>version: 1.00</p>

        <h2>GET /hostname</h2>
        <p>Returns the hostname of the server.</p>
        <p><a href="hostname">/hostname</a></p>

        <h2>GET /ping?host=&lt;host&gt;</h2>
        <p>Pings a specified host and returns the result.</p>
        <p><a href="ping?host=127.0.0.1">/ping?host=127.0.0.1</a></p>
    </body>
    </html>
    """
    return Response(html, mimetype="text/html")


@app.route("/hostname", methods=["GET"])
def get_hostname():
    try:
        hostname = socket.gethostname()
        logging.info("returning hostname: %s", hostname)
        return jsonify({
                "hostname": hostname
            })
    except Exception as e:
        logging.error("Cannot return hostname", exc_info=e)
        return jsonify({"error": str(e)}), 500


@app.route("/ping", methods=["GET"])
def ping():
    host = request.args.get("host", "")
    logging.info("pinging %s", host)
    try:
        result = subprocess.run(
            f"ping -c 1 {host}",
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=3
        )
        return jsonify({
            "host": host,
            "status": "success" if result.returncode == 0 else "failure",
            "output": result.stdout or result.stderr
        })
    except Exception as e:
        logging.error("Cannot ping", exc_info=e)
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    logging.info("Starting the service")
    app.run(host=os.environ.get("BIND_INTERFACE", "127.0.0.1"), port=5000)

