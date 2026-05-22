#!/usr/bin/env python
import sqlite3
from app import app, get_db
from flask import session

# Test the routes
with app.test_client() as client:
    # Create a fake session
    with client.session_transaction() as sess:
        sess['user'] = 'Test User'
        sess['email'] = 'amulyamd46@gmail.com'
    
    print("\n" + "="*50)
    print("Testing Routes")
    print("="*50)
    
    # Test dashboard
    response = client.get('/')
    print(f"Dashboard (/) - Status: {response.status_code}")
    
    # Test transactions
    response = client.get('/transactions')
    print(f"Transactions - Status: {response.status_code}")
    if b'data' in response.data or b'Recent Transactions' in response.data:
        print("  ✓ Transactions template variables OK")
    else:
        print("  ✗ Issue with transactions template variables")
    
    # Test analytics
    response = client.get('/analytics')
    print(f"Analytics - Status: {response.status_code}")
    if b'total_income' in response.data or b'Total Income' in response.data:
        print("  ✓ Analytics template variables OK")
    else:
        print("  ✗ Issue with analytics template variables")
    
    # Test budget
    response = client.get('/budget')
    print(f"Budget - Status: {response.status_code}")
    if b'Monthly Budget' in response.data:
        print("  ✓ Budget template variables OK")
    else:
        print("  ✗ Issue with budget template variables")
    
    # Test chatbot
    response = client.get('/chatbot')
    print(f"Chatbot - Status: {response.status_code}")
    
    print("\n" + "="*50)
    print("All tests completed!")
    print("="*50)
