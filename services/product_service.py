from sqlalchemy import select
from models.product import Product
from sqlalchemy.ext.asyncio import AsyncSession

class ProductService:
    # Agregamos la anotación de tipo AsyncSession para que el inyector la reconozca
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_products(self):
        result = await self.session.execute(select(Product))
        return result.scalars().all()

    async def create_product(self, name: str):
        new_product = Product(name=name)
        self.session.add(new_product)
        await self.session.commit()
        await self.session.refresh(new_product)
        return new_product