from database import Base
from sqlalchemy import Column,Integer,String,Float, ForeignKey,DateTime
from datetime import datetime ,timezone

class User(Base):

    __tablename__ = 'users'

    id = Column(Integer,primary_key= True)
    username = Column(String,unique=True)
    email = Column(String,unique=True)
    hashed_password = Column(String)

class Transaction(Base):

    __tablename__ = 'transaction'

    id = Column(Integer,primary_key= True,index=True)
    title = Column(String)
    amount = Column(Float)
    type = Column(String)
    category = Column(String)
    date = Column(DateTime, default= lambda: datetime.now(timezone.utc))
    owner_id = Column(Integer, ForeignKey("users.id"))

