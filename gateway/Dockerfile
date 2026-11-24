FROM python:3.15.1-alpine3.24
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY translator.py gateway.py ./
EXPOSE 8088
CMD ["python", "-u", "gateway.py"]
