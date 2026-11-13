class Config: SQLALCHEMY_DATABASE_URI = None
 
class Dev(Config): 
    SQLALCHEMY_DATABASE_URI = "sqlite:///dev_sales.db"  
    DEBUG = True

class Testing(Config):
    SQLALCHEMY_DATABASE_URI = "sqlite:///test_sales.db"
    DEBUG = True
    
class Production(Config):
    SQLALCHEMY_DATABASE_URI = "sqlite:///prod_sales.db"
    DEBUG = True
    
    