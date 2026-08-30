import unittest

from auth_client import SessionClient


class Response:
    def __init__(self, status_code, body):
        self.status_code = status_code
        self.body = body

    def json(self):
        return self.body


class Http:
    def __init__(self):
        self.calls = []
        self.responses = []

    def get(self, url, headers):
        self.calls.append(('GET', url, headers))
        return self.responses.pop(0)

    def post(self, url, json):
        self.calls.append(('POST', url, json))
        return self.responses.pop(0)


class Store:
    def __init__(self):
        self.values = {'alice': 'old'}
        self.refresh = {'alice': 'refresh'}

    def get(self, key): return self.values.get(key)
    def refresh_token(self, key): return self.refresh[key]
    def save_access_token(self, key, value): self.values[key] = value
    def delete(self, key): self.values.pop(key, None)


class SessionClientTest(unittest.TestCase):
    def test_refreshes_expired_session(self):
        http = Http()
        http.responses = [Response(401, {}), Response(200, {'access_token': 'new'}), Response(200, {'name': 'Alice'})]
        self.assertEqual(SessionClient(http, 'https://auth.test', Store()).profile('alice')['name'], 'Alice')

    def test_legacy_id_is_readable(self):
        http = Http()
        http.responses = [Response(200, {'name': 'Imported'})]
        SessionClient(http, 'https://auth.test', Store()).profile('legacy/user')
        self.assertEqual(http.calls[0][1], 'https://auth.test/users/legacy/user')


if __name__ == '__main__':
    unittest.main()
