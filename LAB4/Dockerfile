FROM python:3.11-slim-bookworm

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

COPY LAB2/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY LAB2/equipment_register ./equipment_register
COPY LAB2/inventory ./inventory
COPY LAB2/manage.py ./

EXPOSE 8007
CMD ["python", "manage.py", "runserver", "0.0.0.0:8007", "--noreload"]
