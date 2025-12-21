# Tenant-Based API Rate Limiting

## Overview

This implementation provides granular API rate limiting based on tenant plans using Redis for distributed rate limiting.

## Rate Limits by Plan

| Plan       | Requests/Hour |
|------------|---------------|
| Free       | 100           |
| Pro        | 1,000         |
| Enterprise | 10,000        |

## Usage

### Automatic (Middleware)

The `TenantRateLimitMiddleware` automatically enforces rate limits on all `/api/` endpoints based on the organization's plan.

### Manual (Decorator)

Apply rate limiting to specific views:

```python
from api.middleware.rate_limit import rate_limit_per_tenant

@rate_limit_per_tenant(limit=100)
@api_view(['POST'])
def expensive_operation(request):
    # ... your logic
    return Response({"status": "success"})
```

## Response Headers

Rate limit information is included in API responses:

```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 999
X-RateLimit-Reset: 1701361234
```

## Rate Limit Exceeded Response

When the limit is exceeded, users receive:

```json
{
  "error": "Rate limit exceeded",
  "detail": "Your free plan allows 100 requests per hour. Upgrade your plan for higher limits.",
  "retry_after": 3600
}
```

HTTP Status: `429 Too Many Requests`

## Configuration

Rate limits are configured in `api/middleware/rate_limit.py`:

```python
RATE_LIMITS = {
    'free': 100,
    'pro': 1000,
    'enterprise': 10000,
}
```

## Monitoring

Check rate limit usage in Redis:

```bash
# Connect to Redis
redis-cli

# View rate limit keys
KEYS rate_limit:*

# Check specific organization's count
GET rate_limit:<organization-id>
```

## Testing

```python
# Test rate limiting
from django.test import TestCase
from django.contrib.auth import get_user_model

class RateLimitTestCase(TestCase):
    def test_rate_limit_free_plan(self):
        # Make 100 requests - should succeed
 # Make 101st request - should get 429
        pass
```

## Notes

- Rate limits reset every hour
- Unauthenticated requests are not rate-limited by this middleware
- Non-API endpoints (`/admin/`, etc.) are excluded
- Each endpoint can have its own rate limit using the decorator
