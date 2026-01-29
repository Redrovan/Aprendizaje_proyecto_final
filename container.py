from aioinject import Container, Singleton, Scoped
from database.db import AsyncSessionLocal
from services.product_service import ProductService
from services.search_service import SearchService
from llm.llm_client import LLMClient
from sqlalchemy.ext.asyncio import AsyncSession

# Es CRÍTICO añadir -> AsyncSession aquí
def get_session() -> AsyncSession:
    return AsyncSessionLocal()

def create_container() -> Container:
    container = Container()
    
    # Ahora aioinject sabe que get_session devuelve una AsyncSession
    container.register(Scoped(get_session))
    
    # El resto de registros se mantienen
    container.register(Singleton(LLMClient))
    container.register(Scoped(ProductService))
    container.register(Scoped(SearchService))
    
    return container