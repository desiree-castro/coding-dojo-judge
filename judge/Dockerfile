FROM ubuntu:22.04
RUN apt-get update && apt-get install -y     python3 python3-pip     openjdk-17-jdk     g++     nodejs npm     dotnet-sdk-7.0     && apt-get clean
WORKDIR /app
COPY judge.py /app/judge.py
CMD ["python3", "/app/judge.py"]
