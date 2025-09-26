from urllib.parse import urlparse


def parse_ftp_url(url):
    parsed = urlparse(url)
    
    return {
        'username': parsed.username or 'anonymous',  # Use 'anonymous' if None
        'password': parsed.password or '',           # Empty string if None
        'host': parsed.hostname,
        'port': parsed.port or 21,                   # Use 21 if None
        'path': parsed.path
    }


