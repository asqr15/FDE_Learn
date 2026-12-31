# need uv add email-validator, uv add pip-system-certs  

import os
from pathlib import Path
from typing import Literal
from dotenv import load_dotenv
from neo4j import GraphDatabase
from pydantic import BaseModel, EmailStr, Field
from typing import List, Literal, Optional
from fastapi import FastAPI, HTTPException
import strawberry
from strawberry.fastapi import GraphQLRouter



# --- GraphQL Output Types ---
@strawberry.type
class UserType:
    id: str
    name: str
    email: str

@strawberry.type
class DirectoryType:
    id: str
    name: str

@strawberry.type
class FileType:
    id: str
    name: str

@strawberry.type
class FilePathType:
    id: str
    full_path: str

@strawberry.type
class DeleteResponseType:
    status: str
    deleted_id: str
    total_nodes_removed: Optional[int] = 1



class in_schema_usercreate(BaseModel):
    id: str = Field(..., pattern=r"^U-\d+$", examples=["U-01"])
    name: str = Field(..., min_length=1, max_length=100, examples=["aakashraj"])
    email: EmailStr = Field(..., examples=["aakashraj.rv@gwcdata.ai"])

class in_schema_directorycreate(BaseModel):
    id: str = Field(..., pattern=r"^D-\d+$", examples=["D-06"])
    name: str = Field(..., min_length=1, max_length=255, examples=["1.2-advanced-python-and-async"])
    parent_name: str = Field(..., min_length=1, max_length=255, examples=["aakashraj", "module-1-python-and-linux"])

class in_schema_filecreate(BaseModel):
    id: str = Field(..., pattern=r"^F-\d+$", examples=["F-04"])
    name: str = Field(..., min_length=1, max_length=255, examples=["README.md"])
    parent_name: str = Field(..., min_length=1, max_length=255, examples=["1.2-advanced-python-and-async"])

# --- Relationship Schemas ---
class in_schema_containscreate(BaseModel):
    parent_name: str = Field(..., min_length=1, max_length=255, examples=["1.2-advanced-python-and-async"])
    child_id: str = Field(..., pattern=r"^(D|F)-\d+$", examples=["D-06", "F-04"])
    child_type: Literal["DIRECTORY", "FILE"] = Field(..., examples=["FILE"])

class in_schema_ownedbycreate(BaseModel):
    directory_name: str = Field(..., min_length=1, max_length=255, examples=["level-1-data-foundations"])
    user_name: str = Field(..., min_length=1, max_length=100, examples=["aakashraj"])

class in_schema_update_item(BaseModel):
    new_name: str = Field(..., min_length=1, max_length=255, examples=["updated_script.py"])
    new_parent_name: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=255,
        description="Optional: provide to move the file/directory to a different folder",
        examples=["1.2-advanced-python-and-async"],
    )

@strawberry.experimental.pydantic.input(model=in_schema_usercreate, all_fields=True)
class UserCreateInput:
    pass

@strawberry.experimental.pydantic.input(model=in_schema_directorycreate, all_fields=True)
class DirectoryCreateInput:
    pass

@strawberry.experimental.pydantic.input(model=in_schema_filecreate, all_fields=True)
class FileCreateInput:
    pass

@strawberry.experimental.pydantic.input(model=in_schema_update_item, all_fields=True)
class UpdateItemInput:
    pass



class neo4j_database:
    def __init__(self, env_path=None):
        if env_path is None:
            self.env_path = Path(__file__).resolve().parent / ".env"
        else:
            self.env_path = Path(env_path)

        load_dotenv(dotenv_path=self.env_path, override=True)
        self.URI = os.getenv("NEO4J_URI")
        self.AUTH = (os.getenv("NEO4J_USERNAME"), os.getenv("NEO4J_PASSWORD"))
        self.DATABASE = os.getenv("NEO4J_DATABASE")

        self.driver = GraphDatabase.driver(self.URI, auth=self.AUTH)

    def close(self):
        self.driver.close()

    def create_user(self, user_data: in_schema_usercreate):
        records, summary, keys = self.driver.execute_query(
            """
            MERGE (u:USER {id: $id})
            SET u.name = $name,
                u.email = $email
            RETURN u
            """,
            parameters_=user_data.model_dump(),
            database_=self.DATABASE,
        )
        return dict(records[0][keys[0]])

    # Supports both USER (OWNEDBY) and DIRECTORY (CONTAINS) as parent_name
    def create_directory(self, dir_data: in_schema_directorycreate):
        records, summary, keys = self.driver.execute_query(
            """
            MATCH (parent)
            WHERE (parent:USER OR parent:DIRECTORY) AND parent.name = $parent_name
            FOREACH (_ IN CASE WHEN parent:USER THEN [1] ELSE [] END |
                MERGE (d:DIRECTORY {name: $name})-[:OWNEDBY]->(parent)
                ON CREATE SET d.id = $id
            )
            FOREACH (_ IN CASE WHEN parent:DIRECTORY THEN [1] ELSE [] END |
                MERGE (parent)-[:CONTAINS]->(d:DIRECTORY {name: $name})
                ON CREATE SET d.id = $id
            )
            WITH parent
            MATCH (d:DIRECTORY {name: $name})
            WHERE (d)-[:OWNEDBY]->(parent) OR (parent)-[:CONTAINS]->(d)
            RETURN d
            """,
            parameters_=dir_data.model_dump(),
            database_=self.DATABASE,
        )
        if not records:
            raise ValueError(f"Parent '{dir_data.parent_name}' not found.")
        return dict(records[0][keys[0]])

    def create_file(self, file_data: in_schema_filecreate):
        records, summary, keys = self.driver.execute_query(
            """
            MATCH (parent:DIRECTORY {name: $parent_name})
            MERGE (parent)-[:CONTAINS]->(f:FILE {name: $name})
            ON CREATE SET f.id = $id
            RETURN f
            """,
            parameters_=file_data.model_dump(),
            database_=self.DATABASE,
        )
        if not records:
            raise ValueError(f"Parent directory '{file_data.parent_name}' not found.")
        return dict(records[0][keys[0]])

    def create_contains(self, rel_data: in_schema_containscreate):
        query = f"""
        MATCH (parent:DIRECTORY {{name: $parent_name}})
        MATCH (child:{rel_data.child_type} {{id: $child_id}})
        MERGE (parent)-[r:CONTAINS]->(child)
        RETURN parent.name AS parent, type(r) AS rel, child.name AS child
        """
        records, _, _ = self.driver.execute_query(
            query,
            parameters_=rel_data.model_dump(),
            database_=self.DATABASE,
        )
        if not records:
            raise ValueError("Parent directory or child node not found.")
        return records[0].data()

    def create_owned_by(self, rel_data: in_schema_ownedbycreate):
        records, _, _ = self.driver.execute_query(
            """
            MATCH (d:DIRECTORY {name: $directory_name})
            MATCH (u:USER {name: $user_name})
            MERGE (d)-[r:OWNEDBY]->(u)
            RETURN d.name AS directory, type(r) AS rel, u.name AS owner
            """,
            parameters_=rel_data.model_dump(),
            database_=self.DATABASE,
        )
        if not records:
            raise ValueError("Directory or user not found.")
        return records[0].data()

    def all_folder_path(self, user_name):
        self.user_name = user_name
        records, _, _ = self.driver.execute_query(
            """
            MATCH path = (u:USER {name: $user_name})<-[:OWNEDBY]-(root:DIRECTORY)-[:CONTAINS*]->(f:FILE)
            RETURN f.id AS id,
                    u.name + '/' + reduce(p = '', n IN nodes(path)[1..] | p + CASE WHEN p = '' THEN '' ELSE '/' END + n.name) AS full_path
            ORDER BY f.id
            """,
            user_name = self.user_name,
            database_=self.DATABASE,
        )
        return [r.data() for r in records]

    def specific_folder_path(self, user_name: str, file_id: str):
        records, _, _ = self.driver.execute_query(
            """
            MATCH path = (u:USER {name: $user_name})<-[:OWNEDBY]-(root:DIRECTORY)-[:CONTAINS*]->(f:FILE {id: $file_id})
            RETURN f.id AS id,
                   u.name + '/' + reduce(p = '', n IN nodes(path)[1..] | p + CASE WHEN p = '' THEN '' ELSE '/' END + n.name) AS full_path
            """,
            user_name=user_name,
            file_id=file_id,
            database_=self.DATABASE,
        )
        return records[0].data() if records else None


    def list_users(self):
        records, _, _ = self.driver.execute_query(
            """
            MATCH (u:USER)
            RETURN u
            ORDER BY u.id
            """,
            database_=self.DATABASE,
        )
        return [dict(r["u"]) for r in records]

    def update_directory(self, dir_id: str, data: in_schema_update_item):
        records, _, keys = self.driver.execute_query(
            """
            MATCH (d:DIRECTORY {id: $dir_id})
            SET d.name = $new_name
            WITH d
            OPTIONAL MATCH (new_parent)
            WHERE $new_parent_name IS NOT NULL
              AND (new_parent:USER OR new_parent:DIRECTORY)
              AND new_parent.name = $new_parent_name
            FOREACH (_ IN CASE WHEN new_parent IS NOT NULL THEN [1] ELSE [] END |
                FOREACH (r IN [(old_p)-[rel:CONTAINS]->(d) | rel] | DELETE r)
                FOREACH (r IN [(d)-[rel:OWNEDBY]->(old_u) | rel] | DELETE r)
                FOREACH (__ IN CASE WHEN new_parent:USER THEN [1] ELSE [] END |
                    MERGE (d)-[:OWNEDBY]->(new_parent)
                )
                FOREACH (__ IN CASE WHEN new_parent:DIRECTORY THEN [1] ELSE [] END |
                    MERGE (new_parent)-[:CONTAINS]->(d)
                )
            )
            RETURN d
            """,
            dir_id=dir_id,
            **data.model_dump(),
            database_=self.DATABASE,
        )
        if not records:
            raise ValueError(f"Directory '{dir_id}' not found.")
        return dict(records[0][keys[0]])

    def update_file(self, file_id: str, data: in_schema_update_item):
        records, _, keys = self.driver.execute_query(
            """
            MATCH (f:FILE {id: $file_id})
            SET f.name = $new_name
            WITH f
            OPTIONAL MATCH (new_parent:DIRECTORY {name: $new_parent_name})
            WHERE $new_parent_name IS NOT NULL
            FOREACH (_ IN CASE WHEN new_parent IS NOT NULL THEN [1] ELSE [] END |
                FOREACH (r IN [(old_p)-[rel:CONTAINS]->(f) | rel] | DELETE r)
                MERGE (new_parent)-[:CONTAINS]->(f)
            )
            RETURN f
            """,
            file_id=file_id,
            **data.model_dump(),
            database_=self.DATABASE,
        )
        if not records:
            raise ValueError(f"File '{file_id}' not found.")
        return dict(records[0][keys[0]])

    def delete_directory(self, dir_id: str):
        records, summary, _ = self.driver.execute_query(
            """
            MATCH (d:DIRECTORY {id: $dir_id})
            OPTIONAL MATCH (d)-[:CONTAINS*0..]->(descendant)
            DETACH DELETE descendant
            RETURN count(descendant) AS deleted_count
            """,
            dir_id=dir_id,
            database_=self.DATABASE,
        )
        deleted = records[0]["deleted_count"] if records else 0
        if deleted == 0:
            raise ValueError(f"Directory '{dir_id}' not found.")
        return {"deleted_directory_id": dir_id, "total_nodes_removed": deleted}

    def delete_file(self, file_id: str):
        records, summary, _ = self.driver.execute_query(
            """
            MATCH (f:FILE {id: $file_id})
            DETACH DELETE f
            RETURN count(f) AS deleted_count
            """,
            file_id=file_id,
            database_=self.DATABASE,
        )
        if summary.counters.nodes_deleted == 0:
            raise ValueError(f"File '{file_id}' not found.")
        return {"deleted_file_id": file_id}

@strawberry.type
class Query:
    @strawberry.field
    def users(self, info: strawberry.Info) -> List[UserType]:
        db: neo4j_database = info.context["db"]
        return [UserType(**u) for u in db.list_users()]

    @strawberry.field
    def all_folder_paths(self, info: strawberry.Info, user_name: str) -> List[FilePathType]:
        db: neo4j_database = info.context["db"]
        return [FilePathType(**p) for p in db.all_folder_path(user_name)]

    @strawberry.field
    def specific_folder_path(self, info: strawberry.Info, user_name: str, file_id: str) -> Optional[FilePathType]:
        db: neo4j_database = info.context["db"]
        result = db.specific_folder_path(user_name, file_id)
        return FilePathType(**result) if result else None

@strawberry.type
class Mutation:
    @strawberry.mutation
    def create_user(self, info: strawberry.Info, data: UserCreateInput) -> UserType:
        db: neo4j_database = info.context["db"]
        return UserType(**db.create_user(data.to_pydantic()))

    @strawberry.mutation
    def create_directory(self, info: strawberry.Info, data: DirectoryCreateInput) -> DirectoryType:
        db: neo4j_database = info.context["db"]
        return DirectoryType(**db.create_directory(data.to_pydantic()))

    @strawberry.mutation
    def create_file(self, info: strawberry.Info, data: FileCreateInput) -> FileType:
        db: neo4j_database = info.context["db"]
        return FileType(**db.create_file(data.to_pydantic()))

    @strawberry.mutation
    def update_directory(self, info: strawberry.Info, dir_id: str, data: UpdateItemInput) -> DirectoryType:
        db: neo4j_database = info.context["db"]
        return DirectoryType(**db.update_directory(dir_id, data.to_pydantic()))

    @strawberry.mutation
    def update_file(self, info: strawberry.Info, file_id: str, data: UpdateItemInput) -> FileType:
        db: neo4j_database = info.context["db"]
        return FileType(**db.update_file(file_id, data.to_pydantic()))

    @strawberry.mutation
    def delete_directory(self, info: strawberry.Info, dir_id: str) -> DeleteResponseType:
        db: neo4j_database = info.context["db"]
        res = db.delete_directory(dir_id)
        return DeleteResponseType(
            status="deleted",
            deleted_id=res["deleted_directory_id"],
            total_nodes_removed=res["total_nodes_removed"],
        )

    @strawberry.mutation
    def delete_file(self, info: strawberry.Info, file_id: str) -> DeleteResponseType:
        db: neo4j_database = info.context["db"]
        res = db.delete_file(file_id)
        return DeleteResponseType(status="deleted", deleted_id=res["deleted_file_id"])



class rest_api_server:
    def __init__(self, neo4j_db : neo4j_database):
        self.neo4j_db = neo4j_db
        self.api = FastAPI(title="FDE_Learn_folder_hierarchy")
        self.register_graphql()
        self.register_routes()

    def register_graphql(self):
            schema = strawberry.Schema(query=Query, mutation=Mutation)
            graphql_app = GraphQLRouter(
                schema,
                context_getter=lambda: {"db": self.neo4j_db},
            )
            self.api.include_router(graphql_app, prefix="/graphql")

    def register_routes(self):
        @self.api.get("/")
        def home_page():
            return (self.neo4j_db.list_users())
        
        @self.api.get("/{user_name}")
        def user_all_files( user_name: str):
            self.user_name = user_name
            return (self.neo4j_db.all_folder_path(self.user_name))
        
        # CREATE (POST)
        @self.api.get("/{user_name}/{file_id}")
        def user_all_files(user_name: str, file_id: str):
            self.user_name = user_name
            self.file_id = file_id
            return (self.neo4j_db.specific_folder_path(self.user_name,self.file_id))

        @self.api.post("/create_file", status_code=201)
        def create_file(file_data: in_schema_filecreate):
            try:
                return {"status": "created", "file": self.neo4j_db.create_file(file_data)}
            except ValueError as e:
                raise HTTPException(status_code=404, detail=str(e))
            except Exception as e:
                raise HTTPException(status_code=400, detail=str(e))


        @self.api.post("/create_directory", status_code=201)
        def create_directory(dir_data: in_schema_directorycreate):
            try:
                return {"status": "created", "directory": self.neo4j_db.create_directory(dir_data)}
            except ValueError as e:
                raise HTTPException(status_code=404, detail=str(e))
            except Exception as e:
                raise HTTPException(status_code=400, detail=str(e))

        @self.api.post("/create_file", status_code=201)
        def create_file(file_data: in_schema_filecreate):
            try:
                return {"status": "created", "file": self.db.create_file(file_data)}
            except ValueError as e:
                raise HTTPException(status_code=404, detail=str(e))
            except Exception as e:
                raise HTTPException(status_code=400, detail=str(e))

        # UPDATE (PUT)
        @self.api.put("/directories/{dir_id}")
        def update_directory(dir_id: str, payload: in_schema_update_item):
            try:
                return {"status": "updated", "directory": self.neo4j_db.update_directory(dir_id, payload)}
            except ValueError as e:
                raise HTTPException(status_code=404, detail=str(e))

        @self.api.put("/files/{file_id}")
        def update_file(file_id: str, payload: in_schema_update_item):
            try:
                return {"status": "updated", "file": self.neo4j_db.update_file(file_id, payload)}
            except ValueError as e:
                raise HTTPException(status_code=404, detail=str(e))

        # DELETE (DELETE)
        @self.api.delete("/directories/{dir_id}")
        def delete_directory(dir_id: str):
            try:
                return {"status": "deleted", **self.neo4j_db.delete_directory(dir_id)}
            except ValueError as e:
                raise HTTPException(status_code=404, detail=str(e))

        @self.api.delete("/files/{file_id}")
        def delete_file(file_id: str):
            try:
                return {"status": "deleted", **self.neo4j_db.delete_file(file_id)}
            except ValueError as e:
                raise HTTPException(status_code=404, detail=str(e))










server = rest_api_server(neo4j_database())
app = server.api

