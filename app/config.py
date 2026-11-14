import os

class Config: 
    SQLALCHEMY_DATABASE_URI = None
    JWT_SECRET = os.environ.get("JWT_SECRET")
 
class Dev(Config): 
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "sqlite:///dev_sales.db"
    )

class Testing(Config):
    SQLALCHEMY_DATABASE_URI = "sqlite:///test_sales.db"
    DEBUG = True
    
class Production(Config):
    SQLALCHEMY_DATABASE_URI = "sqlite:///prod_sales.db"
    DEBUG = True
    
    