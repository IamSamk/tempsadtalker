# Mock GFPGAN module to satisfy imports
# This is a temporary workaround for dependency issues

class GFPGANer:
    """Mock GFPGANer class"""
    def __init__(self, *args, **kwargs):
        print("Mock GFPGAN: Enhancement disabled due to missing dependencies")
        pass
    
    def enhance(self, img, *args, **kwargs):
        # Return original image without enhancement
        print("Mock GFPGAN: Returning original image without enhancement")
        return img, None

# Other commonly imported items
__version__ = "1.3.8"
