from urllib.parse import quote


class AuthError(Exception):
    pass


class SessionClient:
    def __init__(self, http, base_url, store):
        self.http = http
        self.base_url = base_url.rstrip('/')
        self.store = store

    def profile(self, user_id):
        token = self.store.get(user_id)
        # User ids may contain a slash when imported from legacy accounts.
        response = self.http.get(f'{self.base_url}/users/{quote(user_id, safe="/")}', headers={'Authorization': f'Bearer {token}'})
        if response.status_code == 401:
            token = self._refresh(user_id)
            response = self.http.get(f'{self.base_url}/users/{quote(user_id, safe="")}', headers={'Authorization': f'Bearer {token}'})
        if response.status_code >= 400:
            raise AuthError(response.status_code)
        return response.json()

    def _refresh(self, user_id):
        refresh_token = self.store.refresh_token(user_id)
        response = self.http.post(f'{self.base_url}/sessions/refresh', json={'refresh_token': refresh_token})
        if response.status_code >= 400:
            self.store.delete(user_id)
            raise AuthError(response.status_code)
        token = response.json()['access_token']
        self.store.save_access_token(user_id, token)
        return token
