# NetPluse API

An in-memory FastAPI device API organized into route, service, repository, and event modules. Device data is lost when the process stops.

Install dependencies and start the development server from the project root:

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API documentation is available at `/docs` while the server is running.