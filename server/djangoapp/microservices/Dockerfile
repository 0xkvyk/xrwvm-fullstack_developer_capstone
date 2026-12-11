FROM python:3.9.18-slim-bookworm

WORKDIR /python-docker

COPY requirements.txt requirements.txt

RUN pip3 install --no-cache-dir -r requirements.txt

COPY . .

ENV NLTK_DATA=/python-docker/nltk_data

RUN mkdir -p /python-docker/nltk_data/sentiment \
    && cp sentiment/vader_lexicon.zip /python-docker/nltk_data/sentiment/

EXPOSE 5000

CMD ["python3", "-m", "flask", "run", "--host=0.0.0.0", "--port=5000"]
