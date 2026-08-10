from Test.test_main import client
from main import app
from fastapi import status
from Authentication.auth import get_current_user
from database import sessionlocal
from models import Transaction
from datetime import datetime

def override_get_current_user():
    return {
        'id': 1,
        'username': 'testuser'
    }


def test_todo():

    db = sessionlocal()

    # remove old test data if its exist
    db.query(Transaction).filter(Transaction.id == 99).delete()

    tran = Transaction(
        id = 99,
        title = 'Testing',
        amount = 200,
        type = 'Testing',
        category = 'Testing',
        date = datetime(2026, 8, 9, 21, 57, 20),
        owner_id = 1
    )

    db.add(tran)
    db.commit()


app.dependency_overrides[get_current_user] = override_get_current_user


def test_view_transactions():
    response = client.get('/view/transactions')
    assert response.status_code == status.HTTP_200_OK


def test_read_specific_todos():
    response = client.get('/transactions/99')
    assert response.status_code == status.HTTP_200_OK


def test_create_transactions():

    db = sessionlocal()
    # remove old test data if its exist
    db.query(Transaction).filter(Transaction.id == 0).delete()
    db.commit()

    request_data = {
        "title": "string",
        "amount" : 2000,
        "type" : "string",
        "category": "string",
    }
    response = client.post('/create/transactions', json=request_data)
    assert response.status_code == status.HTTP_201_CREATED
    assert response.json() == {'Message': 'Transaction Successfull.'}


def test_update_transaction():

    request_data = {
        "title": "Updated"
    }
    response = client.put('/transactions/update/99', json=request_data)
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {'Message': 'Transaction Update Sucessfull.'}


def test_delete_transactions():

    response = client.delete('/transactions/delete/99')
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {'Message' : 'Transaction Delete Sucessfull.'}