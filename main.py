from fastapi import FastAPI, HTTPException, Header, Depends, Query
from pydantic import BaseModel, ConfigDict
from typing import List, Optional
from datetime import datetime
from faker import Faker
import random

# Configurar Faker em português
fake = Faker('pt_BR')
Faker.seed(0)

app = FastAPI(
    title="Bank Customer API",
    description="API para gerenciamento de clientes bancários - Cada correntista tem apenas user_id e owner_id",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Database em memória
class Database:
    def __init__(self):
        self.users: dict = {}  # {owner_id: {user_id: user_data}}
        self.owner_sequences: dict = {}  # Controla sequência por owner
    
    def get_next_user_id(self, owner_id: str) -> int:
        """Retorna o próximo user_id sequencial para o owner_id"""
        if owner_id not in self.owner_sequences:
            self.owner_sequences[owner_id] = 1
        else:
            self.owner_sequences[owner_id] += 1
        return self.owner_sequences[owner_id]
    
    def get_users_by_owner(self, owner_id: str) -> List[dict]:
        """Retorna todos os usuários de um owner_id"""
        if owner_id not in self.users:
            return []
        return list(self.users[owner_id].values())
    
    def get_user(self, user_id: int, owner_id: str) -> Optional[dict]:
        """Retorna um usuário específico pelo user_id e owner_id"""
        if owner_id in self.users and user_id in self.users[owner_id]:
            return self.users[owner_id][user_id]
        return None
    
    def add_user(self, user_data: dict) -> tuple[str, int]:
        """Adiciona usuário com owner_id e user_id"""
        owner_id = user_data['owner_id']
        user_id = user_data['user_id']
        
        if owner_id not in self.users:
            self.users[owner_id] = {}
        
        self.users[owner_id][user_id] = user_data
        return owner_id, user_id
    
    def update_user(self, user_id: int, owner_id: str, user_data: dict) -> bool:
        """Atualiza um usuário existente"""
        if owner_id in self.users and user_id in self.users[owner_id]:
            self.users[owner_id][user_id] = user_data
            return True
        return False
    
    def delete_user(self, user_id: int, owner_id: str) -> bool:
        """Remove um usuário"""
        if owner_id in self.users and user_id in self.users[owner_id]:
            del self.users[owner_id][user_id]
            return True
        return False
    
    def user_has_data(self, owner_id: str) -> bool:
        """Verifica se o owner_id já tem dados"""
        return owner_id in self.users and len(self.users[owner_id]) > 0
    
    def reset_owner_sequence(self, owner_id: str):
        """Reseta a sequência de um owner"""
        if owner_id in self.owner_sequences:
            del self.owner_sequences[owner_id]

# Instância do database
db = Database()

# Pydantic Models
class Account(BaseModel):
    number: str
    agency: str
    balance: float
    limit: float

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "number": "12345-6",
                "agency": "0001",
                "balance": 1500.50,
                "limit": 1000.0
            }
        }
    )

class Feature(BaseModel):
    icon: str
    description: str

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "icon": "https://example.com/icons/invest.svg",
                "description": "Invista com segurança e bons retornos"
            }
        }
    )

class Card(BaseModel):
    number: str
    limit: float

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "number": "**** **** **** 1234",
                "limit": 2000.0
            }
        }
    )

class News(BaseModel):
    icon: str
    description: str

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "icon": "https://example.com/icons/credit.svg",
                "description": "Novas oportunidades de investimento disponíveis!"
            }
        }
    )

class UserCreate(BaseModel):
    name: str
    account: Account
    features: List[Feature] = []
    card: Card
    news: List[News] = []

class UserResponse(UserCreate):
    user_id: int  # Único ID sequencial por owner
    owner_id: str # String qualquer do "dono"
    created_at: str
    updated_at: str

class SeedResponse(BaseModel):
    message: str
    users_created: int
    owner_id: str
    user_ids: List[int]

class SeedRequest(BaseModel):
    count: int = Query(default=5, ge=1, le=20, description="Número de usuários a serem gerados")

# Dependency to get owner_id from header
def get_owner_id(owner_id: str = Header(..., alias="X-User-ID")):
    """O X-User-ID no header identifica quem é o DONO dos dados"""
    if not owner_id:
        raise HTTPException(status_code=400, detail="X-User-ID header is required")
    return owner_id

# Gerar dados realistas com Faker
def generate_fake_user(owner_id: str, user_id: int):
    """Gera um usuário bancário realista"""
    
    icons = [
        "https://digitalinnovationone.github.io/santander-dev-week-2023-api/icons/credit.svg",
        "https://digitalinnovationone.github.io/santander-dev-week-2023-api/icons/invest.svg",
        "https://digitalinnovationone.github.io/santander-dev-week-2023-api/icons/insurance.svg",
        "https://digitalinnovationone.github.io/santander-dev-week-2023-api/icons/loan.svg",
        "https://digitalinnovationone.github.io/santander-dev-week-2023-api/icons/pix.svg"
    ]
    
    feature_descriptions = [
        "Invista com segurança e bons retornos",
        "Proteja seu patrimônio com nossos seguros",
        "Empréstimos com taxas especiais para você",
        "Transfira instantaneamente com Pix",
        "Cartão com cashback e benefícios exclusivos"
    ]
    
    news_descriptions = [
        "Novas oportunidades de investimento disponíveis!",
        "Seu limite especial foi aprovado!",
        "Conheça nossos fundos de investimento exclusivos",
        "Proteja seu futuro com nossos planos de previdência",
        "Taxas reduzidas para empréstimos pessoais"
    ]
    
    name = fake.name()
    balance = round(random.uniform(100, 10000), 2)
    account_limit = round(balance * 0.3, 2)
    card_limit = round(balance * 0.5, 2)
    
    return {
        "name": name,
        "account": {
            "number": f"{user_id:05d}-{random.randint(1, 9)}",
            "agency": str(fake.random_number(digits=4, fix_len=True)),
            "balance": balance,
            "limit": account_limit
        },
        "card": {
            "number": f"**** **** **** {user_id:04d}",
            "limit": card_limit
        },
        "features": [
            {
                "icon": random.choice(icons),
                "description": random.choice(feature_descriptions)
            } for _ in range(random.randint(1, 3))
        ],
        "news": [
            {
                "icon": random.choice(icons),
                "description": f"{name.split()[0]}, {random.choice(news_descriptions)}"
            } for _ in range(random.randint(1, 2))
        ]
    }

def get_seed_data(owner_id: str, count: int = 5):
    """Retorna dados de seed gerados com Faker"""
    current_time = datetime.now().isoformat()
    users = []
    
    for i in range(count):
        user_id = db.get_next_user_id(owner_id)
        fake_user_data = generate_fake_user(owner_id, user_id)
        
        account = Account(**fake_user_data["account"])
        card = Card(**fake_user_data["card"])
        features = [Feature(**feature) for feature in fake_user_data["features"]]
        news = [News(**news_item) for news_item in fake_user_data["news"]]
        
        user_with_meta = {
            "user_id": user_id,
            "owner_id": owner_id,
            "created_at": current_time,
            "updated_at": current_time,
            "name": fake_user_data["name"],
            "account": account,
            "card": card,
            "features": features,
            "news": news
        }
        users.append(user_with_meta)
    
    return users

# Popular dados iniciais
def populate_initial_data():
    initial_owners = ["demo_user_1", "demo_user_2"]
    
    for owner_id in initial_owners:
        seed_users = get_seed_data(owner_id, 3)
        for user_data in seed_users:
            db.add_user(user_data)

populate_initial_data()

# ENDPOINTS
@app.post("/seed", response_model=SeedResponse, tags=["Seed"])
def seed_initial_data(
    seed_request: SeedRequest = SeedRequest(),
    owner_id: str = Depends(get_owner_id)
):
    """Cria dados iniciais realistas para o usuário"""
    
    if db.user_has_data(owner_id):
        raise HTTPException(
            status_code=400,
            detail="User already has data. Use /seed/reset to clear data first."
        )
    
    seed_users = get_seed_data(owner_id, seed_request.count)
    created_user_ids = []
    
    for user_data in seed_users:
        db.add_user(user_data)
        created_user_ids.append(user_data["user_id"])
    
    return SeedResponse(
        message=f"Successfully created {seed_request.count} realistic users",
        users_created=len(created_user_ids),
        owner_id=owner_id,
        user_ids=created_user_ids
    )

@app.post("/seed/reset", response_model=SeedResponse, tags=["Seed"])
def reset_and_seed_data(
    seed_request: SeedRequest = SeedRequest(),
    owner_id: str = Depends(get_owner_id)
):
    """Reseta todos os dados do usuário e cria novos"""
    
    # Remove todos os usuários do owner_id
    if owner_id in db.users:
        del db.users[owner_id]
    
    # Reseta a sequência
    db.reset_owner_sequence(owner_id)
    
    # Cria novos dados
    seed_users = get_seed_data(owner_id, seed_request.count)
    created_user_ids = []
    
    for user_data in seed_users:
        db.add_user(user_data)
        created_user_ids.append(user_data["user_id"])
    
    return SeedResponse(
        message=f"Data reset successfully. Created {seed_request.count} new users",
        users_created=len(created_user_ids),
        owner_id=owner_id,
        user_ids=created_user_ids
    )

@app.delete("/seed", tags=["Seed"])
def clear_all_data(owner_id: str = Depends(get_owner_id)):
    """Remove TODOS os dados do usuário"""
    
    if owner_id in db.users:
        del db.users[owner_id]
    
    db.reset_owner_sequence(owner_id)
    
    return {
        "message": f"All data cleared for user {owner_id}",
        "owner_id": owner_id
    }

# CRUD Operations
@app.post("/users/", response_model=UserResponse, status_code=201, tags=["Users"])
def create_user(user: UserCreate, owner_id: str = Depends(get_owner_id)):
    """Cria um novo usuário bancário"""
    current_time = datetime.now().isoformat()
    user_id = db.get_next_user_id(owner_id)
    
    user_data = {
        "user_id": user_id,
        "owner_id": owner_id,
        "created_at": current_time,
        "updated_at": current_time,
        **user.model_dump()
    }
    
    db.add_user(user_data)
    
    return UserResponse(**user_data)

@app.get("/users/", response_model=List[UserResponse], tags=["Users"])
def get_users(owner_id: str = Depends(get_owner_id)):
    """Retorna todos os usuários do owner_id"""
    users = db.get_users_by_owner(owner_id)
    return [UserResponse(**user) for user in users]

@app.get("/users/{user_id}", response_model=UserResponse, tags=["Users"])
def get_user(user_id: int, owner_id: str = Depends(get_owner_id)):
    """Retorna um usuário específico pelo user_id"""
    user = db.get_user(user_id, owner_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return UserResponse(**user)

@app.put("/users/{user_id}", response_model=UserResponse, tags=["Users"])
def update_user(user_id: int, user: UserCreate, owner_id: str = Depends(get_owner_id)):
    """Atualiza um usuário existente"""
    existing_user = db.get_user(user_id, owner_id)
    if not existing_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    current_time = datetime.now().isoformat()
    
    updated_user = {
        "user_id": user_id,
        "owner_id": owner_id,
        "created_at": existing_user["created_at"],
        "updated_at": current_time,
        **user.model_dump()
    }
    
    if not db.update_user(user_id, owner_id, updated_user):
        raise HTTPException(status_code=404, detail="User not found")
    
    return UserResponse(**updated_user)

@app.delete("/users/{user_id}", tags=["Users"])
def delete_user(user_id: int, owner_id: str = Depends(get_owner_id)):
    """Remove um usuário"""
    if not db.delete_user(user_id, owner_id):
        raise HTTPException(status_code=404, detail="User not found")
    
    return {"message": "User deleted successfully"}

# Health check
@app.get("/", tags=["Health"])
def health_check():
    total_users = sum(len(users) for users in db.users.values())
    return {
        "status": "healthy", 
        "message": "Bank Customer API is running",
        "total_owners": len(db.users),
        "total_users": total_users,
        "documentation": "/docs"
    }

@app.get("/stats", tags=["Analytics"])
def get_stats(owner_id: str = Depends(get_owner_id)):
    """Estatísticas dos dados do owner"""
    user_clients = db.get_users_by_owner(owner_id)
    
    if not user_clients:
        return {
            "owner_id": owner_id,
            "message": "No users found. Use /seed to generate data."
        }
    
    balances = [user["account"].balance for user in user_clients]
    user_ids = [user["user_id"] for user in user_clients]
    
    return {
        "owner_id": owner_id,
        "total_users": len(user_clients),
        "user_id_range": f"{min(user_ids)} - {max(user_ids)}",
        "total_balance": sum(balances),
        "average_balance": round(sum(balances) / len(balances), 2),
        "total_credit_limit": sum(user["card"]["limit"] for user in user_clients)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)