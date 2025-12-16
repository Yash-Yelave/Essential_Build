from app import create_app
from waitress import serve

app = create_app()

if __name__ == '__main__':
    # Bind to localhost only as per deployment rules
    serve(app, host='127.0.0.1', port=8080)
