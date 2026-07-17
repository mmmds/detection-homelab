FROM python:3.11-slim
WORKDIR /app
RUN echo "FLAG{invoice_seeyov6mi4ehu4chiegen0ce}" > /flag.txt
RUN apt-get update && apt-get install -y --no-install-recommends curl
COPY invoice_app.py .
RUN pip install --no-cache-dir flask
ENV NODE_ENV=production
EXPOSE 5000
CMD ["python", "invoice_app.py"]
