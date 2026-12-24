import logging


class ClientIPFilter(logging.Filter):
    def filter(self, record):
        try:
            record.client_ip = record.request.getpeername()[0]
        except (AttributeError, OSError):
            record.client_ip = "unknown"
        return True
