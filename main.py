import strawberry
import base64
from fastapi import FastAPI, Request
from strawberry.fastapi import GraphQLRouter
from strawberry.types import Info
from aioinject.ext.fastapi import AioInjectMiddleware
from container import create_container
from services.product_service import ProductService
from services.search_service import SearchService
from llm.llm_client import LLMClient

@strawberry.type
class ProductType:
    id: int
    name: str

@strawberry.type
class Query:
    @strawberry.field
    async def products(self, info: Info) -> list[ProductType]:
        context = info.context["aioinject_context"]
        service = await context.resolve(ProductService)
        prods = await service.list_products()
        return [ProductType(id=p.id, name=p.name) for p in prods]

    @strawberry.field
    async def searchIntelligent(self, info: Info, query: str) -> list[str]:
        context = info.context["aioinject_context"]
        service = await context.resolve(SearchService)
        result = await service.semanticSearch(query)
        return result["products"]

@strawberry.type
class Mutation:
    @strawberry.mutation
    async def addProduct(self, info: Info, name: str) -> ProductType:
        context = info.context["aioinject_context"]
        service = await context.resolve(ProductService)
        new_prod = await service.create_product(name)
        return ProductType(id=new_prod.id, name=new_prod.name)

    @strawberry.mutation
    async def analyzeImage(self, info: Info, image: str) -> str:
        """Recibe imagen base64 y devuelve el análisis de la IA."""
        context = info.context["aioinject_context"]
        llm = await context.resolve(LLMClient)
        image_bytes = base64.b64decode(image)
        return await llm.analyze_image_and_recommend(image_bytes)

schema = strawberry.Schema(query=Query, mutation=Mutation)

async def get_context(request: Request):
    return {"request": request, "aioinject_context": getattr(request.state, "aioinject_context", None)}

app = FastAPI()
container = create_container()
app.add_middleware(AioInjectMiddleware, container=container)
app.include_router(GraphQLRouter(schema, context_getter=get_context), prefix="/graphql")