from django.core.files.storage import FileSystemStorage

from .base import *

                                        

DEBUG = True

ALLOWED_HOSTS = ['*', 'localhost', '.localhost']                          

# EMAIL_BACKEND is now inherited from .env file via base.py

DEFAULT_FILE_STORAGE = 'django.core.files.storage.FileSystemStorage'

                                                                             
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

DEFAULT_FILE_STORAGE = 'django.core.files.storage.FileSystemStorage'

                                                                               
class LocalPrivateStorage(FileSystemStorage):
    location = str(BASE_DIR / 'private_media')                                              
    base_url = '/private_media/'

                                         
PRIVATE_FILE_STORAGE = LocalPrivateStorage()

                                                               
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'unique-snowflake',
    }
}

                                             
CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels.layers.InMemoryChannelLayer"
    },
}

                                               
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True