import os

class Config: 
    SQLALCHEMY_DATABASE_URI = None
    JWT_SECRET = os.environ.get("JWT_SECRET")
 
class Dev(Config): 
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL",
        "DATABASE_PATH_DEV")

class Testing(Config):
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL","DATABASE_PATH_TEST")
    DEBUG = True
    
class Production(Config):
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", "DATABASE_PATH_PROD")
    DEBUG = True
    
    