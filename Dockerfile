#A Dockerfile is just a recipe that says:

#Start with Python
#Copy my code into the box
#Install Flask
#Run the app

FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["python", "app.py"]