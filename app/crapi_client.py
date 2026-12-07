import httpx

# Here is the github page for all of the specs: https://github.com/OWASP/crAPI/blob/develop/openapi-spec/crapi-openapi-spec.json 

class CrAPIClient:

    def __init__(self, base_url="http://host.docker.internal:8888"):
        self.base_url = base_url.rstrip("/")
        self.client = httpx.Client(base_url=self.base_url, timeout=10.0)
        self.token = None

    def login(self, email: str, password: str):
        response = self.client.post("/identity/api/auth/login", json={"email": email, "password": password})

        response.raise_for_status()

        data = response.json()

        # Adjust this field to match the actual authentication response from the crAPI
        # FIXME: Placeholder for the actual token field in the response
        self.token = data.get("token")
        if not self.token:
            raise ValueError("Login failed: No authentication token received.")
        return "Successfully authenticated"

    # ChatGPT helped me with this method
    def _authenticated_request(self, method, endpoint, **kwargs):
        if not self.token:
            raise ValueError("Authentication required. Please login first.")

        headers = kwargs.pop("headers", {})
        headers["Authorization"] = f"Bearer {self.token}"

        return self.client.request(method, endpoint, headers=headers, **kwargs)

    def get_profile(self):
        response = self._authenticated_request("GET", "/identity/api/v2/user/dashboard")
        response.raise_for_status()
        return response.json()

    def get_recent_posts(self, limit: int = 10, offset: int = 0):
        if not 1 <= limit <= 20:
            raise ValueError("Limit must be between 1 and 20.")
        
        if offset < 0:
            raise ValueError("Offset must be a non-negative integer.")

        response = self._authenticated_request("GET", "/community/api/v2/community/posts/recent", params={"limit": limit, "offset": offset})

        response.raise_for_status()
        return response.json()

    def close(self):
        self.client.close()