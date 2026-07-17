FROM python:3.11-slim
WORKDIR /app
RUN echo "FLAG{ping_mad1thai0xae4zohthahquah}" > /flag.txt
RUN apt-get update && apt-get install -y --no-install-recommends curl iputils-ping
COPY ping_api.py .
RUN pip install --no-cache-dir flask
ENV BIND_INTERFACE=0.0.0.0
EXPOSE 5000
CMD ["python", "ping_api.py"]