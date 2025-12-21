import clamd
from django.conf import settings
from django.core.exceptions import ValidationError
import logging

logger = logging.getLogger(__name__)


class VirusScanner:
    """
    Virus scanner utility using ClamAV.
    """
    
    def __init__(self):
        self.clamav_host = getattr(settings, 'CLAMAV_HOST', 'localhost')
        self.clamav_port = getattr(settings, 'CLAMAV_PORT', 3310)
        self.enabled = getattr(settings, 'VIRUS_SCANNING_ENABLED', True)
        
    def _get_client(self):
        """Get ClamAV client connection."""
        try:
            cd = clamd.ClamdNetworkSocket(self.clamav_host, self.clamav_port)
            # Test connection
            cd.ping()
            return cd
        except Exception as e:
            logger.error(f"Failed to connect to ClamAV: {e}")
            if self.enabled:
                raise ConnectionError(f"Cannot connect to ClamAV service: {e}")
            return None
    
    def scan_file(self, file_obj):
        """
        Scan a file object for viruses.
        
        Args:
            file_obj: Django UploadedFile object
            
        Returns:
            dict: {'virus_found': bool, 'virus_name': str or None, 'scan_result': str}
            
        Raises:
            ValidationError: If virus is found
            ConnectionError: If ClamAV is not available and scanning is enabled
        """
        if not self.enabled:
            logger.info("Virus scanning is disabled")
            return {'virus_found': False, 'virus_name': None, 'scan_result': 'SKIPPED'}
        
        client = self._get_client()
        if not client:
            return {'virus_found': False, 'virus_name': None, 'scan_result': 'NO_SCANNER'}
        
        try:
            # Read file content
            file_obj.seek(0)
            file_content = file_obj.read()
            file_obj.seek(0)  # Reset file pointer
            
            # Scan content
            scan_result = client.instream(file_content)
            
            # Parse result
            result_value = list(scan_result.values())[0]
            
            if result_value[0] == 'FOUND':
                virus_name = result_value[1]
                logger.warning(f"Virus found in upload: {virus_name}")
                
                return {
                    'virus_found': True,
                    'virus_name': virus_name,
                    'scan_result': 'VIRUS_FOUND'
                }
            else:
                logger.info(f"File scan clean: {file_obj.name}")
                return {
                    'virus_found': False,
                    'virus_name': None,
                    'scan_result': 'CLEAN'
                }
                
        except Exception as e:
            logger.error(f"Error scanning file: {e}")
            if self.enabled:
                raise
            return {'virus_found': False, 'virus_name': None, 'scan_result': 'ERROR'}
    
    def validate_file(self, file_obj):
        """
        Validate file is virus-free, raise ValidationError if infected.
        
        Args:
            file_obj: Django UploadedFile object
            
        Raises:
            ValidationError: If virus is found
        """
        result = self.scan_file(file_obj)
        
        if result['virus_found']:
            raise ValidationError(
                f"File upload rejected: virus detected ({result['virus_name']}). "
                f"Please scan your file and try again."
            )
        
        return result


# Singleton instance
_scanner = VirusScanner()


def scan_uploaded_file(file_obj):
    """
    Convenience function to scan an uploaded file.
    
    Args:
        file_obj: Django UploadedFile object
        
    Returns:
        dict: scan result
        
    Raises:
        ValidationError: If virus is found
    """
    return _scanner.validate_file(file_obj)
