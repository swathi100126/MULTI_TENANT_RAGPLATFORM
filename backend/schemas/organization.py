from pydantic import BaseModel


class OrganizationCreate(BaseModel):
    name: str
    industry: str


class OrganizationResponse(BaseModel):
    id: str
    name: str
    industry: str
