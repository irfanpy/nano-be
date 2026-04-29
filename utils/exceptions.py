from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is not None:
        errors = response.data
        # Flatten single-key error dicts to a readable message
        if isinstance(errors, dict) and 'detail' not in errors:
            flat = []
            for field, messages in errors.items():
                if isinstance(messages, list):
                    for msg in messages:
                        flat.append(f'{field}: {msg}')
                else:
                    flat.append(f'{field}: {messages}')
            response.data = {'detail': ' | '.join(flat), 'errors': errors}

    return response
