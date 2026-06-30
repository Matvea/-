import time
import requests

URL = "http://127.0.0.1:8000/currencies"

REQUESTS_COUNT = 100

start = time.time()

for _ in range(REQUESTS_COUNT):
    response = requests.get(URL)

end = time.time()

print("=" * 40)
print(f"Requests: {REQUESTS_COUNT}")
print(f"Status code: {response.status_code}")
print(f"Total time: {end - start:.3f} sec")
print(f"Average: {(end-start)/REQUESTS_COUNT:.5f} sec/request")
print("=" * 40)