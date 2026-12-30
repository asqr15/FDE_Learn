import sqlite3
import ladybug
from tinydb import TinyDB, Query, where
import datetime
from typing import Literal, Optional
from pydantic import BaseModel, Field
from fastapi import FastAPI, HTTPException, APIRouter

class sqlite_database:
    def __init__(self,db_name):
        self.db_name = db_name

    def initialize_db(self):
        with sqlite3.connect(self.db_name) as sqlite_connection:
            sqldb_cursor = sqlite_connection.cursor()

            sqldb_cursor.execute("""
                CREATE TABLE IF NOT EXISTS TICKETS (
                    TICKET_ID           INTEGER PRIMARY KEY AUTOINCREMENT,
                    TITLE               NVARCHAR(250) NOT NULL,
                    SERVICE_NAME        NVARCHAR(250) NOT NULL,
                    CREATED_AT          DATETIME      NOT NULL,
                    UPDATED_AT          DATETIME      NOT NULL
                )
            """)

            sqldb_cursor.execute("""
                CREATE TABLE IF NOT EXISTS TICKET_LOGS (
                    LOG_ID              INTEGER PRIMARY KEY AUTOINCREMENT,
                    TICKET_ID           INTEGER       NOT NULL,
                    TICKET_STATUS       NVARCHAR(50)  NOT NULL,
                    ENGINEER_ID         INTIGER       NOT NULL,
                    ENGINEER            NVARCHAR(250) NOT NULL,
                    TICKET_COMMENTS     TEXT,
                    INSERTED_AT         DATETIME      NOT NULL,
                    IS_VALID            BOOLEAN       NOT NULL DEFAULT 1,
                    FOREIGN KEY (TICKET_ID) REFERENCES TICKETS(TICKET_ID)
                )
            """)
        
            sqlite_connection.commit()
        return (f'{self.db_name}: Initialized')

    def clear_all_data(self):
        with sqlite3.connect(self.db_name) as sqlite_connection:
            sqldb_cursor = sqlite_connection.cursor()

            sqldb_cursor.execute("""
                drop table if exists TICKET_LOGS
            """)
            
            sqldb_cursor.execute("""
                drop table if exists tickets
            """)
            sqlite_connection.commit()
        return (f'{self.db_name}: Cleared')

    def load_mock_data(self):
        with sqlite3.connect(self.db_name) as sqlite_connection:
            sqldb_cursor = sqlite_connection.cursor() 

            sqldb_cursor.execute("""
                INSERT INTO TICKETS (TITLE, SERVICE_NAME, CREATED_AT, UPDATED_AT)
                VALUES ('api Failure', 'auth-service', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
            """)

            sqldb_cursor.execute("""
                INSERT INTO TICKETS (TITLE, SERVICE_NAME, CREATED_AT, UPDATED_AT)
                VALUES ('Unable to pay Bill', 'billing-api', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
            """)

            sqldb_cursor.execute("""
                INSERT INTO TICKET_LOGS (TICKET_ID, TICKET_STATUS, ENGINEER_ID, ENGINEER, TICKET_COMMENTS, INSERTED_AT, IS_VALID)
                VALUES (1, 'OPEN', 2, 'Rahul', 'Analysing the issue', CURRENT_TIMESTAMP, True)
            """)

            sqldb_cursor.execute("""
                INSERT INTO TICKET_LOGS (TICKET_ID, TICKET_STATUS, ENGINEER_ID, ENGINEER, TICKET_COMMENTS, INSERTED_AT, IS_VALID)
                VALUES (2, 'OPEN', 3, 'Ram', 'Analysing the issue', CURRENT_TIMESTAMP, True)
            """)

            sqldb_cursor.execute("""
                INSERT INTO TICKET_LOGS (TICKET_ID, TICKET_STATUS, ENGINEER_ID, ENGINEER, TICKET_COMMENTS, INSERTED_AT, IS_VALID)
                VALUES (2, 'IN_PROGRESS', 3, 'Ram', 'Transaction Declined by Bank', CURRENT_TIMESTAMP, True)
            """)

            sqlite_connection.commit()
        return (f'{self.db_name}: Mock Data Created')
    
    def fetch_all_data(self):
        rows = [] 
        with sqlite3.connect(self.db_name) as sqlite_connection:
            sqlite_connection.row_factory = sqlite3.Row
            sqldb_cursor = sqlite_connection.cursor() 
            
            sqldb_cursor.execute(f"""
                SELECT
                    TICKETS.TICKET_ID AS TICKETS__TICKET_ID, TICKETS.TITLE AS TICKETS__TITLE, TICKETS.SERVICE_NAME AS TICKETS__SERVICE_NAME, TICKETS.CREATED_AT AS TICKETS__CREATED_AT, TICKETS.UPDATED_AT AS TICKETS__UPDATED_AT,
                    TICKET_LOGS.LOG_ID, TICKET_LOGS.TICKET_STATUS AS TICKET_LOGS__TICKET_STATUS, TICKET_LOGS.ENGINEER_ID as TICKET_LOGS__ENGINEER_ID, TICKET_LOGS.ENGINEER AS TICKET_LOGS__ENGINEER, TICKET_LOGS.TICKET_COMMENTS AS TICKET_LOGS__TICKET_COMMENTS, TICKET_LOGS.INSERTED_AT AS TICKET_LOGS__INSERTED_AT, TICKET_LOGS.IS_VALID AS TICKET_LOGS__IS_VALID 
                FROM TICKETS
                JOIN TICKET_LOGS
                ON TICKETS.TICKET_ID = TICKET_LOGS.TICKET_ID 
            """)

            for row in sqldb_cursor.fetchall():
                rows.append(dict(row))

            return rows
    def fetch_latest_ticket_engineer(self, ticket_id: int):
        with sqlite3.connect(self.db_name) as sqlite_connection:
            sqlite_connection.row_factory = sqlite3.Row
            sqldb_cursor = sqlite_connection.cursor()

            sqldb_cursor.execute("""
                SELECT ENGINEER_ID, ENGINEER
                FROM TICKET_LOGS
                WHERE TICKET_ID = ?
                ORDER BY LOG_ID DESC
                LIMIT 1
            """, (ticket_id,))

            row = sqldb_cursor.fetchone()
            if row:
                return {"engineer_id": row["ENGINEER_ID"], "engineer": row["ENGINEER"]}
            return None

    def is_engineer_available(self, engineer_id):
        self.engineer_id = engineer_id

        with sqlite3.connect(self.db_name) as sqlite_connection:
            sqlite_connection.row_factory = sqlite3.Row
            sqldb_cursor = sqlite_connection.cursor() 
            
            sqldb_cursor.execute("""
                SELECT COUNT(DISTINCT TICKET_ID)
                FROM TICKET_LOGS
                WHERE ENGINEER_ID = ?
                  AND IS_VALID = 1
                  AND LOG_ID IN (
                      SELECT MAX(LOG_ID)
                      FROM TICKET_LOGS
                      GROUP BY TICKET_ID
                  )
                  AND TICKET_STATUS IN ('OPEN', 'IN_PROGRESS')
            """, (self.engineer_id,))

            active_tasks = sqldb_cursor.fetchone()[0]

            return active_tasks == 0

    def add_ticket(self, title,service_name,ticket_status,engineer_id = None,engineer= None ,ticket_comments="",is_valid=True,ticket_id=None,log_id=None):
        self.ticket_id = ticket_id
        self.title = title
        self.service_name = service_name
        self.ticket_status = ticket_status
        self.engineer_id = engineer_id
        self.engineer = engineer
        self.ticket_comments = ticket_comments
        self.is_valid = is_valid
        self.ticket_id = ticket_id
        self.log_id = log_id
        with sqlite3.connect(self.db_name) as sqlite_connection:
            sqldb_cursor = sqlite_connection.cursor()

            sqldb_cursor.execute(
                """
                    INSERT INTO TICKETS (TICKET_ID, TITLE, SERVICE_NAME, CREATED_AT, UPDATED_AT)
                    VALUES (?, ?, ?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
                    ON CONFLICT (TICKET_ID)
                    DO UPDATE SET
                        TITLE = excluded.TITLE,
                        SERVICE_NAME = excluded.SERVICE_NAME,
                        UPDATED_AT = excluded.UPDATED_AT
                    RETURNING TICKET_ID
                """,
                (self.ticket_id, self.title, self.service_name),
            )
            resolved_ticket_id = sqldb_cursor.fetchone()[0]

            sqldb_cursor.execute(
                """
                    INSERT INTO TICKET_LOGS (
                            LOG_ID, TICKET_ID, TICKET_STATUS, ENGINEER_ID, ENGINEER, TICKET_COMMENTS, INSERTED_AT, IS_VALID
                        )
                        VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP, ?)
                        ON CONFLICT (LOG_ID)
                        DO UPDATE SET
                            TICKET_ID       = excluded.TICKET_ID,
                            TICKET_STATUS   = excluded.TICKET_STATUS,
                            ENGINEER_ID     = excluded.ENGINEER_ID,
                            ENGINEER        = excluded.ENGINEER,
                            TICKET_COMMENTS = excluded.TICKET_COMMENTS,
                            IS_VALID        = excluded.IS_VALID
                        RETURNING LOG_ID
                    """,
                    (self.log_id,resolved_ticket_id,self.ticket_status,self.engineer_id,self.engineer,self.ticket_comments,self.is_valid),
                )
            resolved_log_id = sqldb_cursor.fetchone()[0]
            
            sqlite_connection.commit()

        return {"TICKET_ID": resolved_ticket_id, "LOG_ID": resolved_log_id}

    
class ladybug_database:
    def __init__(self,db_name):
        self.db_name = db_name
        self.db = ladybug.Database(self.db_name )
    
    def initialize_db (self):
        ladybug_connection = ladybug.Connection(self.db)
        ladybug_connection.execute("""
            CREATE NODE TABLE IF NOT EXISTS ENGINEER (
                ID INT64,
                NAME STRING,
                ROLE STRING,
                INSERTED_AT TIMESTAMP,
                UPDATED_AT TIMESTAMP,
                IS_VALID BOOL,
                PRIMARY KEY (ID)
            )
        """)
        ladybug_connection.execute("""
            CREATE NODE TABLE IF NOT EXISTS SERVICE (
                ID INT64,
                NAME STRING,
                TIER STRING,
                INSERTED_AT TIMESTAMP,
                UPDATED_AT TIMESTAMP,
                IS_VALID BOOL,
                PRIMARY KEY (ID)
            )
        """)
        ladybug_connection.execute("""
            CREATE REL TABLE IF NOT EXISTS REPORTS_TO (
                FROM ENGINEER TO ENGINEER
            )
        """)

        ladybug_connection.execute("""
            CREATE REL TABLE IF NOT EXISTS OWNED_BY (
                FROM SERVICE TO ENGINEER
            )
        """)
        return (f'{self.db_name}: Initialized')

    def clear_all_data(self):
        ladybug_connection = ladybug.Connection(self.db)

        ladybug_connection.execute("""DROP TABLE IF EXISTS REPORTS_TO""")
        ladybug_connection.execute("""DROP TABLE IF EXISTS OWNED_BY""")

        ladybug_connection.execute("""DROP TABLE IF EXISTS ENGINEER""")
        ladybug_connection.execute("""DROP TABLE IF EXISTS SERVICE""")

        return (f'{self.db_name}: Cleared')

    def load_mock_data(self):
        ladybug_connection = ladybug.Connection(self.db)
        ladybug_connection.execute("""
            MERGE (e1: ENGINEER {ID: 1})
            SET e1.NAME = 'Aakash', e1.ROLE = 'DATABASE', e1.INSERTED_AT = current_timestamp(), 
            e1.UPDATED_AT = current_timestamp(), e1.IS_VALID = true

        """)

        ladybug_connection.execute("""
            MERGE (e2:ENGINEER {ID: 2} )
            SET e2.NAME = 'Rahul', e2.ROLE = 'Tech Lead',
                e2.INSERTED_AT = current_timestamp(), e2.UPDATED_AT = current_timestamp(), e2.IS_VALID = true
        """)
        ladybug_connection.execute("""
            MERGE (e3:ENGINEER {ID: 3})
            SET e3.NAME = 'Ram', e3.ROLE = 'Backend Engineer',
                e3.INSERTED_AT = current_timestamp(), e3.UPDATED_AT = current_timestamp(), e3.IS_VALID = true
        """)

        ladybug_connection.execute("""
            MERGE (s1:SERVICE {ID: 101})
            SET s1.NAME = 'billing-api', s1.TIER = 'Tier-1',
                s1.INSERTED_AT = current_timestamp(), s1.UPDATED_AT = current_timestamp(), s1.IS_VALID = true
        """)
        ladybug_connection.execute("""
            MERGE (s2:SERVICE {ID: 102})
            SET s2.NAME = 'auth-service', s2.TIER = 'Tier-2',
                s2.INSERTED_AT = current_timestamp(), s2.UPDATED_AT = current_timestamp(), s2.IS_VALID = true
        """)

        ladybug_connection.execute("""
            MERGE (s1:SERVICE {ID: 103})
            SET s1.NAME = 'system engineer', s1.TIER = 'Tier-1',
                s1.INSERTED_AT = current_timestamp(), s1.UPDATED_AT = current_timestamp(), s1.IS_VALID = true
        """)
        ladybug_connection.execute("""
            MERGE (s2:SERVICE {ID: 104})
            SET s2.NAME = 'network engineer', s2.TIER = 'Tier-2',
                s2.INSERTED_AT = current_timestamp(), s2.UPDATED_AT = current_timestamp(), s2.IS_VALID = true
        """)
        ladybug_connection.execute("""
            MERGE (s2:SERVICE {ID: 105})
            SET s2.NAME = 'data engineer', s2.TIER = 'Tier-2',
                s2.INSERTED_AT = current_timestamp(), s2.UPDATED_AT = current_timestamp(), s2.IS_VALID = true
        """)

        ladybug_connection.execute("""
            MATCH (EMP:ENGINEER {ID: 3}), (MGR:ENGINEER {ID:2})
            MERGE (EMP)-[:REPORTS_TO]->(MGR)
        """)

        ladybug_connection.execute("""
            MATCH (EMP:ENGINEER {ID:2}), (MGR:ENGINEER {ID:1})
            MERGE (EMP)-[:REPORTS_TO]->(MGR)
        """)

        ladybug_connection.execute("""
            MATCH (s:SERVICE {ID: 101}), (eng:ENGINEER {ID: 3})
            MERGE (s)-[:OWNED_BY]->(eng)
        """)
        ladybug_connection.execute("""
            MATCH (s:SERVICE {ID: 102}), (eng:ENGINEER {ID: 2})
            MERGE (s)-[:OWNED_BY]->(eng)
        """)

        return (f'{self.db_name}: Mock Data Created')

    def fetch_escalation_managers(self, engineer_id):
        self.engineer_id = engineer_id
        ladybug_connection = ladybug.Connection(self.db)

        result = ladybug_connection.execute("""
            MATCH (emp:ENGINEER {ID : $eng_id }) -[:REPORTS_TO] -> (mgr:ENGINEER)
            return (mgr.NAME)
        """,{"eng_id": self.engineer_id})

        if result.has_next():
            return result.get_next()[0]
        return None


    def fetch_all_data(self, limit = 100):
        self.limit = limit
        ladybug_connection = ladybug.Connection(self.db)

        result = ladybug_connection.execute(f"""
            MATCH (NODES) -[RELATIONSHIPS]-> (M_NODES)
            RETURN NODES, RELATIONSHIPS, M_NODES
            LIMIT $limit
        """, {"limit": self.limit})

        rows = []
        while result.has_next():
            rows.append(result.get_next())

        return rows

    def add_engineer(self, engineer_name, engineer_id, engineer_role, engineer_working, manager_id = None, service_id = None):
        self.engineer_name = engineer_name
        self.engineer_id = engineer_id
        self.engineer_role = engineer_role
        self.manager_id = manager_id
        self.service_id = service_id
        self.engineer_working = engineer_working

        ladybug_connection = ladybug.Connection(self.db)

        ladybug_connection.execute("""
            MERGE (eng:ENGINEER {ID: $engineer_id})
            SET eng.NAME = $engineer_name,
            eng.ROLE = $engineer_role,
            eng.INSERTED_AT = coalesce(eng.INSERTED_AT, current_timestamp()),
            eng.UPDATED_AT = current_timestamp(),
            eng.IS_VALID = $engineer_working
        """, {"engineer_id" : self.engineer_id, "engineer_name": self.engineer_name, "engineer_role": self.engineer_role, "engineer_working": self.engineer_working})

        if self.manager_id is not None:
            ladybug_connection.execute("""
                MATCH (emp:ENGINEER {ID: $engineer_id}), (mgr:ENGINEER {ID: $manager_id})
                MERGE (emp)-[:REPORTS_TO]->(mgr)
            """, {"engineer_id" : self.engineer_id, "manager_id": self.manager_id})

        if self.service_id is not None:
            ladybug_connection.execute("""
                MATCH (ser:SERVICE {ID: $service_id}), (emp:ENGINEER {ID: $engineer_id})
                MERGE (ser)-[:OWNED_BY]->(emp)
            """, {"service_id": self.service_id, "engineer_id" : self.engineer_id})

        result = {
            "engineer_id": self.engineer_id,
            "engineer_name": self.engineer_name,
            "engineer_role": self.engineer_role,
            "manager_id": self.manager_id,
            "service_id": self.service_id,
            "engineer_working": self.engineer_working,
        }

        return result

    def fetch_service_owner(self, service_name):
        ladybug_connection = ladybug.Connection(self.db)

        result = ladybug_connection.execute("""
            MATCH (s:SERVICE {NAME: $service_name})-[:OWNED_BY]->(eng:ENGINEER)
            WHERE eng.IS_VALID = true
            RETURN eng.ID, eng.NAME
        """, {"service_name": service_name})

        owners = []
        while result.has_next():
            row = result.get_next()
            owners.append({"engineer_id": row[0], "engineer": row[1]})

        return owners

class tinydb_database:
    def __init__(self, db_name, sqlite_database, ladybug_database ):
        self.sqlite_database = sqlite_database
        self.ladybug_database = ladybug_database
        self.db_name = db_name

    def upsert_all_data(self):
        frontend_db = TinyDB(self.db_name, indent=2)
        feed = frontend_db.table('tickets_feed')
        Ticket = Query()

        sql_rows = self.sqlite_database.fetch_all_data()

        for record in sql_rows:
            merged_doc = {
            "TICKET_ID": record.get('TICKETS__TICKET_ID'),
            "TITLE": record.get('TICKETS__TITLE'),
            "SERVICE_NAME": record.get('TICKETS__SERVICE_NAME'),
            "CREATED_AT": record.get('TICKETS__CREATED_AT'),
            "UPDATED_AT": record.get('TICKETS__UPDATED_AT'),
            "LOG_ID": record.get('LOG_ID'),
            "TICKET_STATUS" : record.get('TICKET_LOGS__TICKET_STATUS'),
            "ENGINEER_ID": record.get('TICKET_LOGS__ENGINEER_ID'),
            "ENGINEER": record.get('TICKET_LOGS__ENGINEER'),
            "TICKET_COMMENTS": record.get('TICKET_LOGS__TICKET_COMMENTS'),
            "INSERTED_AT": record.get('TICKET_LOGS__INSERTED_AT'),
            "IS_VALID": record.get('TICKET_LOGS__IS_VALID'),
            "ESCALATION_MANAGER":  self.ladybug_database.fetch_escalation_managers( record.get('TICKET_LOGS__ENGINEER_ID') )
        }
        
            feed.upsert(merged_doc, where("LOG_ID") == merged_doc["LOG_ID"])

        all_records = feed.all()
        frontend_db.close()

        return all_records
    def all_records(self):
        frontend_db = TinyDB(self.db_name, indent=2)
        feed = frontend_db.table('tickets_feed')
        all_records = feed.all()
        frontend_db.close()

        return all_records

    def pick_specific_ticket(self, ticket_id):
        self.ticket_id = ticket_id
        frontend_db = TinyDB(self.db_name, indent=2)
        feed = frontend_db.table('tickets_feed')
        Ticket = Query()

        records = feed.search(Ticket.TICKET_ID == self.ticket_id)
        frontend_db.close()

        return records




class schema_ticketcreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=250)
    service_name: str = Field(..., min_length=1, max_length=250)
    ticket_status: Literal["OPEN", "IN_PROGRESS", "RESOLVED", "CLOSED"] = "OPEN"
    engineer_id: Optional[int] = Field(default=None, gt=0)
    engineer: Optional[str] = Field(default=None, min_length=1, max_length=250)
    ticket_comments: str = ""
    is_valid: bool = True
    ticket_id: Optional[int] = None
    log_id: Optional[int] = None


class schema_ticketfeedrecord(BaseModel):
    TICKET_ID: int
    TITLE: str
    SERVICE_NAME: str
    CREATED_AT: str
    UPDATED_AT: str
    LOG_ID: int
    TICKET_STATUS: str
    ENGINEER_ID: int
    ENGINEER: str
    TICKET_COMMENTS: Optional[str] = None
    INSERTED_AT: str
    IS_VALID: bool
    ESCALATION_MANAGER: Optional[str] = None

class schema_engineercreate(BaseModel):
    engineer_id: int = Field(..., gt=0)
    engineer_name: str = Field(..., min_length=1, max_length=250)
    engineer_role: str = Field(..., min_length=1, max_length=250)
    manager_id: Optional[int] = Field(default=None, gt=0)
    service_id: Optional[Literal[101, 102, 103, 104, 105]] = None
    engineer_working: bool = True

class main:
    def __init__(self, sqlite_database, ladybug_database,tinydb_database):
        self.sqlite_database = sqlite_database
        self.ladybug_database = ladybug_database
        self.tinydb_database = tinydb_database


    def initialize_db(self):
        self.sqlite_database.clear_all_data()
        self.sqlite_database.initialize_db()
        self.sqlite_database.load_mock_data()

        self.ladybug_database.clear_all_data()
        self.ladybug_database.initialize_db()
        self.ladybug_database.load_mock_data()

    def update_frontend_data(self):
        self.tinydb_database.upsert_all_data()
        return True

    def create_ticket(self, create_ticket_data):
        if create_ticket_data.ticket_id is None:
            all_engineers_in_service = self.ladybug_database.fetch_service_owner(
                create_ticket_data.service_name
            )

            assigned = False
            for eng in all_engineers_in_service:
                is_free = self.sqlite_database.is_engineer_available(eng["engineer_id"])
                if is_free:
                    create_ticket_data.engineer_id = eng["engineer_id"]
                    create_ticket_data.engineer = eng["engineer"]
                    assigned = True
                    break

            if not assigned:
                raise ValueError(
                    f"No available engineer found for service: {create_ticket_data.service_name}"
                )
        else:
            if create_ticket_data.engineer_id is None or create_ticket_data.engineer is None:
                existing_eng = self.sqlite_database.fetch_latest_ticket_engineer(
                    create_ticket_data.ticket_id
                )
                if not existing_eng:
                    raise ValueError(f"Ticket ID {create_ticket_data.ticket_id} not found")
                if create_ticket_data.engineer_id is None:
                    create_ticket_data.engineer_id = existing_eng["engineer_id"]
                if create_ticket_data.engineer is None:
                    create_ticket_data.engineer = existing_eng["engineer"]

        result = self.sqlite_database.add_ticket(
            title=create_ticket_data.title,
            service_name=create_ticket_data.service_name,
            ticket_status=create_ticket_data.ticket_status,
            engineer_id=create_ticket_data.engineer_id,
            engineer=create_ticket_data.engineer,
            ticket_comments=create_ticket_data.ticket_comments,
            is_valid=create_ticket_data.is_valid,
            ticket_id=create_ticket_data.ticket_id,
            log_id=None
        )
        self.update_frontend_data()
        return result

    def add_engineer(self, create_engineer_data):
        result = self.ladybug_database.add_engineer(
            engineer_name= create_engineer_data.engineer_name,
            engineer_id= create_engineer_data.engineer_id,
            engineer_role= create_engineer_data.engineer_role,
            engineer_working= create_engineer_data.engineer_working,
            manager_id= create_engineer_data.manager_id,
            service_id= create_engineer_data.service_id,
        )
        self.update_frontend_data()
        return result

    def get_all_data(self):
        return (self.tinydb_database.all_records())

    def get_specific_ticket(self, ticket_id: int):
        return (self.tinydb_database.pick_specific_ticket(ticket_id))


class api_server:
    def __init__(self, app_service: main):
        self.main = app_service
        self.api = FastAPI(title="Ticket Pipeline API")
        self.ticket_route = APIRouter(prefix="/ticket", tags=["Tickets"])
        self.engineer_route = APIRouter(prefix="/engineer", tags=["Engineers"])
        self._register_routes()
        self.api.include_router(self.ticket_route)
        self.api.include_router(self.engineer_route)

    def _register_routes(self):
        @self.ticket_route.get("/all")
        def list_all_tickets():
            return self.main.get_all_data()

        @self.ticket_route.get("/{ticket_id}")
        def get_ticket(ticket_id: int):
            records = self.main.get_specific_ticket(ticket_id)
            if not records:
                raise HTTPException(status_code=404, detail="Ticket not found")
            return records

        @self.ticket_route.post("/create/", status_code=201)
        def create_new_ticket(ticket_data: schema_ticketcreate):
            try:
                return self.main.create_ticket(ticket_data)
            except ValueError as e:
                raise HTTPException(status_code=400, detail=str(e))


        @self.engineer_route.post("/create/", status_code=201)
        def create_manager(engineer_data: schema_engineercreate):
            try:
                return self.main.add_engineer(engineer_data)  
            except ValueError as e:
                raise HTTPException(status_code=400, detail=str(e))              






    
sql_instance01 = sqlite_database('transactions_db.db')
graph_instance01 = ladybug_database('ogg_hierarchy')
tinydb_instance01 = tinydb_database('frontend_feed.json', sql_instance01, graph_instance01 )

app_logic = main(sql_instance01, graph_instance01, tinydb_instance01)
app_logic.initialize_db()
tinydb_instance01.upsert_all_data()
server = api_server(app_logic)
app = server.api

# graph_instance01.add_engineer(
#     engineer_name='Mohan',
#     engineer_id=4,
#     engineer_role='Backend Engineer',
#     reports_to='Rahul',
#     engineer_working=True,
#     owned_by='auth-service',
#     manager_id=2,
#     service_id=102,
# )