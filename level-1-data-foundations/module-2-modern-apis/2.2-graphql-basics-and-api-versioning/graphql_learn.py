import strawberry
from fastapi import FastAPI
from strawberry.fastapi import GraphQLRouter

# 1. Define a Type
@strawberry.type
class User:
    id: str
    name: str

# 2. Define a Query + Resolver
@strawberry.type
class Query:
    @strawberry.field
    def hello_user(self) -> User:
        return User(id="U-01", name="aakashraj")

# 3. Build Schema & Mount on FastAPI
schema = strawberry.Schema(query=Query)
app = FastAPI()
app.include_router(GraphQLRouter(schema), prefix="/graphql")
