import json
import os
import time
from google import genai
from google.genai import types


def lookup_product_price(product_id: str) -> dict:
    """Looks up a product's name, price, and stock status from products.json."""
    with open("products.json", "r", encoding="utf-8-sig") as f:
        catalog = json.load(f)

    product = catalog.get(product_id.lower().strip())
    if not product:
        return {"error": f"Product '{product_id}' not found in catalog."}
    return product


price_lookup_tool = {
    "type": "function",
    "name": "lookup_product_price",
    "description": "Looks up the price and stock availability of a product from the local catalog.",
    "parameters": {
        "type": "object",
        "properties": {
            "product_id": {
                "type": "string",
                "description": "The product slug ID, e.g., 'solar-lamp', 'wifi-router', or 'power-bank'.",
            }
        },
        "required": ["product_id"],
    },
}


def run_agent(user_prompt: str):
    t0 = time.time()
    client = genai.Client(
        api_key=os.environ["GEMINI_API_KEY"],
        http_options=types.HttpOptions(timeout=20_000),
    )
    model_name = "gemini-4-hydrogen"

    print(f"User: {user_prompt}\n", flush=True)
    print(f"[{time.time() - t0:.1f}s] Sending request to {model_name}...", flush=True)

    # Step 1: Send prompt + tool declaration to the model
    interaction = client.interactions.create(
        model=model_name,
        input=user_prompt,
        tools=[price_lookup_tool],
        generation_config={"thinking_level": "low"},
    )
    print(f"[{time.time() - t0:.1f}s] Response 1 received.", flush=True)

    # Step 2: Inspect steps for a function_call request
    tool_calls = [step for step in interaction.steps if step.type == "function_call"]

    if tool_calls:
        function_results = []
        for call in tool_calls:
            print(f"[Model requested tool]: {call.name}({call.arguments})", flush=True)

            # Step 3: Execute local Python function
            if call.name == "lookup_product_price":
                result = lookup_product_price(**call.arguments)
            else:
                result = {"error": f"Unknown tool '{call.name}'"}

            print(f"[Local tool output]:    {result}\n", flush=True)

            function_results.append(
                {
                    "type": "function_result",
                    "name": call.name,
                    "call_id": call.id,
                    "result": json.dumps(result),
                }
            )

        # Step 4: Return tool output to the model for final synthesis
        print(f"[{time.time() - t0:.1f}s] Sending tool result back to model...", flush=True)
        final_interaction = client.interactions.create(
            model=model_name,
            previous_interaction_id=interaction.id,
            tools=[price_lookup_tool],
            input=function_results,
            generation_config={"thinking_level": "low"},
        )
        print(f"[{time.time() - t0:.1f}s] Final response received.\n", flush=True)
        print(f"Agent: {final_interaction.output_text}", flush=True)
    else:
        print(f"Agent: {interaction.output_text}", flush=True)


if __name__ == "__main__":
    run_agent("How much does the solar lamp cost, and is it in stock?")