from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

import database_model
from models import Product

from database import session,engine

app=FastAPI()

app.add_middleware(
    
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


database_model.Base.metadata.create_all(bind=engine)

#@app.get("/")
#def greet():
    #return "Welcome"

products=[
    Product(id=1,name='Phone',description="Flagship Phone",price=99.99,quantity=100),
    Product(id=2,name='Laptop',description="Flagship Laptop",price=99.99,quantity=100),
    Product(id=3,name='iPad',description="New iPad",price=199.99,quantity=50),
    Product(id=4,name='Laptop Table',description="Accessories",price=59.99,quantity=40)
    
    
]
def get_db():
    try:
        db = session()
        yield db
    finally:
        db.close()
        
        
        
def init_db():
    db=session()
    count=db.query(database_model.Product).count()
    
    if count==0:
        for product in products:
            db.add(database_model.Product(**product.model_dump()))
        
        db.commit()

init_db()


@app.get("/products/")
def get_all_products(db: Session = Depends(get_db)):
    db_products=db.query(database_model.Product).all()
     
    return db_products 

@app.get('/products/{id}')
def get_product(id:int, db : Session= Depends(get_db) ):
    db_product=db.query(database_model.Product).filter(database_model.Product.id==id).first()
    if db_product:
        return db_product
        
    return "Product not found"


@app.post('/products/')
def create_product(product:Product,db:Session=Depends(get_db)):
    
    db.add(database_model.Product(**product.model_dump()))
    db.commit()
    return "Product added"


@app.put('/products/{id}')
def edit_product(id:int, product:Product,db:Session=Depends(get_db)):

   db_product=db.query(database_model.Product).filter(database_model.Product.id==id).first()
   if db_product:
       db_product.name=product.name
       db_product.description=product.description
       db_product.price=product.price
       db_product.quantity=product.quantity
       
       db.commit()
       return "Product Updated"
   else:
       return "Product not found"



@app.delete('/products/{id}')
def delete_product(id:int,db:Session=Depends(get_db)):

    db_product=db.query(database_model.Product).filter(database_model.Product.id==id).first()
    if db_product:
        db.delete(db_product)
        db.commit()
        return "Product deleted"
    return "Product not found"
            
    