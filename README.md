![Nexlevr Quest 1: Tool-Use Agent Header](images/header.webp)

# Quest 1: Your First Tool-Using AI (Product Price Lookup)

A Python script demonstrating how an AI model uses <Expansion term="function calling">A structured interface allowing an LLM to request external code execution with typed arguments.</Expansion> to retrieve real-time product pricing from a local JSON file (`products.json`) before answering a user's question.

## How the Tool-Use Loop Works

1. **Tool Declaration & Prompt Submission:** The application sends the user's natural-language question alongside a JSON schema describing `lookup_product_price` (its name, purpose, and required `product_id` parameter).
2. **Intent Recognition & Function Call Request:** The model recognizes it does not know the store's prices natively. Instead of hallucinating a price, it pauses text generation and outputs a structured `function_call` object (`lookup_product_price(product_id="solar-lamp")`).
3. **Local Execution:** The Python script intercepts the `function_call`, runs the actual `lookup_product_price()` function against `products.json`, and captures the structured dictionary result (`price_zar: 249.99`, `in_stock: true`).
4. **Result Injection & Final Synthesis:** The script passes the function's output back to the model linked to the original interaction ID (`function_result`). The model reads the grounded data and generates a clear, accurate response for the user.

## Setup & Run

Install the SDK:

```bash
pip install google-genai
```

Set your API key and run `main.py`:

**Windows (Command Prompt):**
```dos
set GEMINI_API_KEY=your_api_key_here
python main.py
```

**Windows (PowerShell):**
```powershell
$env:GEMINI_API_KEY="your_api_key_here"
python main.py
```

**macOS / Linux:**
```bash
export GEMINI_API_KEY="your_api_key_here"
python main.py
```

## Sample Output

![Sample Terminal Output](images/sample-output.png)

```text
User: How much does the solar lamp cost, and is it in stock?

[Model requested tool]: lookup_product_price({'product_id': 'solar-lamp'})
[Local tool output]:    {'name': 'Solar Study Lamp', 'price_zar': 249.99, 'in_stock': True}

Agent: The Solar Study Lamp costs R249.99 and is currently in stock.
```