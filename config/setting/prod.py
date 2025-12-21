from .base import *

                                       

DEBUG = False

SECRET_KEY = config('SECRET_KEY')                                                  

                                               
ALLOWED_HOSTS = config('ALLOWED_HOSTS', cast=Csv)

                   
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_SECURE = True
SECURE_SSL_REDIRECT = True                           
SECURE_HSTS_SECONDS = 31536000         
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_BROWSER_XSS_FILTER = True
X_FRAME_OPTIONS = 'DENY'

                             
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

                                      
                                                                   
                                                 
                                                         
                                                             
                                                   
                                                                      
                              
                                      
   
                                                                              

                                                    
                                                                   
                            


     

                                                                                   
                                                                                                      
                                                               
                         
                                                                                                                              
                                                            
                                                                                     