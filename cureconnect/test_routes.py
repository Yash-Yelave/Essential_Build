from app import create_app

app = create_app()
client = app.test_client()

def test_route(path):
    response = client.get(path, follow_redirects=True)
    print(f"Path: {path} | Status: {response.status_code}")
    if response.status_code == 200:
        # We can check response data to see where we landed
        if b'Patient Login' in response.data:
            print("  -> Page: Patient Login")
        elif b'CureConnect Admin' in response.data:
            print("  -> Page: Admin Login")
        elif b'404 Not Found' in response.data:
            print("  -> Page: 404 Not Found")
        else:
            print("  -> Page: Unknown")
    elif response.status_code == 404:
        print("  -> 404 Not Found")
    elif response.status_code == 500:
        print("  -> 500 Internal Server Error")

print("--- Testing Routes ---")
test_route('/')
test_route('/login')
test_route('/admin/login')
test_route('/user/dashboard') # Should redirect to login or 403
