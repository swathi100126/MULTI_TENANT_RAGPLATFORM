import requests

# FastAPI backend URL
BASE_URL = "http://127.0.0.1:8000"


def signup_user(email, password):
    url = f"{BASE_URL}/auth/signup"

    response = requests.post(
        url,
        json={
            "email": email,
            "password": password
        },
        timeout=30
    )

    return response


def login_user(email, password):
    url = f"{BASE_URL}/auth/login"

    response = requests.post(
        url,
        json={
            "email": email,
            "password": password
        },
        timeout=30
    )

    return response
def create_organization(name, industry, access_token):
    url = f"{BASE_URL}/organizations"

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    response = requests.post(
        url,
        json={
            "name": name,
            "industry": industry
        },
        headers=headers,
        timeout=30
    )

    return response
def create_chatbot(organization_id, name, description, access_token):
    url = f"{BASE_URL}/chatbots"

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    response = requests.post(
        url,
        json={
            "organization_id": organization_id,
            "name": name,
            "description": description
        },
        headers=headers,
        timeout=30
    )

    return response
def get_my_organizations(access_token):
    url = f"{BASE_URL}/organizations"

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    response = requests.get(
        url,
        headers=headers,
        timeout=30
    )

    return response
def upload_document(organization_id, chatbot_id, file, access_token):

    url = f"{BASE_URL}/documents/upload"

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    files = {
        "file": (
            file.name,
            file.getvalue(),
            "application/pdf"
        )
    }

    data = {
        "organization_id": organization_id,
        "chatbot_id": chatbot_id
    }

    response = requests.post(
        url,
        headers=headers,
        files=files,
        data=data,
        timeout=120
    )

    return response
def get_my_chatbots(organization_id, access_token):

    url = f"{BASE_URL}/chatbots"

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    params = {
        "organization_id": organization_id
    }

    response = requests.get(
        url,
        headers=headers,
        params=params,
        timeout=30
    )

    return response
def ask_chatbot(organization_id, chatbot_id, question, access_token):

    url = f"{BASE_URL}/chat/ask"

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    response = requests.post(
        url,
        headers=headers,
        json={
            "organization_id": organization_id,
            "chatbot_id": chatbot_id,
            "question": question
        },
        timeout=120
    )

    return response
def get_my_documents(organization_id, chatbot_id, access_token):

    url = f"{BASE_URL}/documents"

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    params = {
        "organization_id": organization_id,
        "chatbot_id": chatbot_id
    }

    response = requests.get(
        url,
        headers=headers,
        params=params,
        timeout=30
    )

    return response
def delete_document(
    document_id,
    organization_id,
    chatbot_id,
    access_token
):
    url = f"{BASE_URL}/documents/{document_id}"

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    params = {
        "organization_id": organization_id,
        "chatbot_id": chatbot_id
    }

    response = requests.delete(
        url,
        headers=headers,
        params=params,
        timeout=30
    )

    return response