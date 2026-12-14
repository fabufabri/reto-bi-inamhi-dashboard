FROM mcr.microsoft.com/playwright/python:v1.49.1-noble
WORKDIR /workspace
COPY scraping/requirements.txt /workspace/requirements.txt
RUN pip install --no-cache-dir -r /workspace/requirements.txt
COPY scraping /workspace/scraping
COPY data /workspace/data
ENV PYTHONPATH=/workspace
CMD ["python", "scraping/worker.py"]
