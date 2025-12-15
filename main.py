import asyncio
from dedalus_labs import AsyncDedalus, DedalusRunner
from dotenv import load_dotenv

load_dotenv()

async def main():
    client = AsyncDedalus()
    runner = DedalusRunner(client)

    response = await runner.run(
        input="Find linkedin info of Staxel",
        model="openai/gpt-4.1",
        # model="openai/gpt-4o-mini",
        mcp_servers=["staxel/linkedin-search-mcp"]
        # mcp_servers=["http://0.0.0.0:8080/mcp"]
    )

    print(response.final_output)

if __name__ == "__main__":
    asyncio.run(main())
