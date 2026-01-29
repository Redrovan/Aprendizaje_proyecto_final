from llm.llm_client import LLMClient

class SearchService:
    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client

    async def semanticSearch(self, query: str):
        return await self.llm_client.extract_entities(query)