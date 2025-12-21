import uuid
import logging
from asgiref.local import Local                           

logger = logging.getLogger(__name__)

_request_local = Local()                                        

class RequestIDMiddleware:
    """
    Generates a unique Request-ID for each request and adds it to the request object.
    Also makes it available to loggers via thread-local storage.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request_id = request.headers.get('X-Request-ID')
        if not request_id:
            request_id = str(uuid.uuid4())
        request.request_id = request_id

                                              
        _request_local.request_id = request_id

        response = self.get_response(request)
        response['X-Request-ID'] = request_id
        return response

    def process_exception(self, request, exception):
        logger.exception("Exception caught by RequestIDMiddleware", exc_info=exception, extra={'request_id': getattr(request, 'request_id', 'N/A')})
        return None                                                       


class RequestIDFilter(logging.Filter):
    """
    A logging filter that adds the request ID to log records.
    """
    def filter(self, record):
        record.request_id = getattr(_request_local, 'request_id', 'N/A')
        return True