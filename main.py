from database import engine,sessionlocal
from fastapi import FastAPI,Depends,HTTPException,Query
from fastapi.responses import JSONResponse
from models import User,Transaction
import models
from pydantic import BaseModel,Field
from sqlalchemy.orm import Session
from typing import Annotated,Optional
from Authentication import auth
from Authentication.auth import get_current_user



app = FastAPI()

class createTransaction(BaseModel):
    title : str
    amount : float = Field(...,gt= 0)
    type : str = Field(..., description='type must be either "income" or "expense"')
    category : str

class updateTransaction(BaseModel):
    title : Optional[str] = Field(default= None)
    amount : Optional[float]  = Field(default= None, gt = 0)
    type : Optional[str] = Field(default= None)
    category : Optional[str]  = Field(default= None)




models.Base.metadata.create_all(bind = engine)
app.include_router(auth.router)


def get_db():
    db = sessionlocal()
    try:
        yield db
    finally:
        db.close()

db_dependancy = Annotated[Session, Depends(get_db)]
user_dependancy = Annotated[dict, Depends(get_current_user)]

# Transaction dekhar jonno
@app.get('/view/transactions')
def view_transactions(user : user_dependancy,db:db_dependancy):
    if user is None: 
        raise HTTPException(status_code=401, detail='Failed Authentication')
    
    return db.query(Transaction).filter(Transaction.owner_id == user.get('id')).all()

@app.get('/transactions/filter')
def view_transaction_by_filter(user: user_dependancy,db : db_dependancy, type : str = Query('income', description='Show Data Basis on Income or Expense'),
category : str =Query('Food',description='Show Data Basis on Catagory'),maximum_amount : float = Query(100),minimum_amount : float = Query(5000)):
    
    if user is None: 
        raise HTTPException(status_code=401, detail='Failed Authentication')

    quary =  db.query(Transaction).filter(Transaction.owner_id == user.get("id")).all()

    if quary is None:
        raise HTTPException(status_code= 404, detail='Transaction Not Found.')

    if type is not ['income','expense']:
        raise HTTPException(status_code= 404, detail='Invalide Type you Input.')

    if type in ['income','expense']:
        quary = db.query(Transaction).filter(Transaction.owner_id == user.get("id")).filter(Transaction.type == type).all()

    if category:
        quary = db.query(Transaction).filter(Transaction.owner_id == user.get("id")).filter(Transaction.category == category).all()

    if minimum_amount is not None:
        quary = quary.filter(Transaction.amount >= minimum_amount)

    if maximum_amount is not None:
        quary = quary.filter(Transaction.amount >= maximum_amount)

    return quary
    

@app.get('/transactions/{transaction_id}')
def view_transactions(user : user_dependancy, db:db_dependancy, transaction_id : int):

    if user is None: 
        raise HTTPException(status_code=401, detail='Failed Authentication')
    
    tran_by = db.query(Transaction).filter(Transaction.owner_id == user.get('id')).filter(Transaction.id == transaction_id).first()

    if tran_by is None:
        raise HTTPException(status_code= 404, detail='Transaction Not Found.')
    
    return tran_by


    

# Create a New Transactions 
@app.post('/create/transactions')
def create_transactions(user : user_dependancy,db : db_dependancy, tr : createTransaction):

    if user is None: 
        raise HTTPException(status_code=401, detail='Failed Authentication')
    
    tran = Transaction(**tr.model_dump(), owner_id = user.get('id'))
    db.add(tran)
    db.commit()
    return JSONResponse(status_code= 201, content= {'Message': 'Transaction Successfull.'})


# Transaction Update Korar Jonno 
@app.put('/transactions/update/{transaction_id}')
def update_transaction(user : user_dependancy, db:db_dependancy,transaction_id : int ,upTrans : updateTransaction):

    if user is None: 
        raise HTTPException(status_code=401, detail='Failed Authentication')
    
    trans_by = db.query(Transaction).filter(Transaction.owner_id == user.get('id')).filter(Transaction.id == transaction_id).first()
    if trans_by is None:
        raise HTTPException(status_code=404, content={'Message' : 'Transaction Not Found.'})

    update = upTrans.model_dump(exclude_unset= True)

    for key,value in update.items():
        setattr(trans_by,key,value)

    db.commit()
    return JSONResponse(status_code= 200, content={'Message': 'Transaction Update Sucessfull.'})


@app.delete('/transactions/delete/{transaction_id}')
def delete_transactions(user : user_dependancy,db:db_dependancy, transaction_id : int):

    if user is None: 
        raise HTTPException(status_code=401, detail='Failed Authentication')
    
    trans_by = db.query(Transaction).filter(Transaction.owner_id == user.get('id')).filter(Transaction.id == transaction_id).first()

    if trans_by is None:
            raise HTTPException(status_code=404, detail={'Message' : 'Transaction Not Found.'})

    db.query(Transaction).filter(Transaction.owner_id == user.get('id')).filter(Transaction.id == transaction_id).delete()
    db.commit()
    return JSONResponse(status_code= 200, content={'Message' : 'Transaction Delete Sucessfull.'})
    