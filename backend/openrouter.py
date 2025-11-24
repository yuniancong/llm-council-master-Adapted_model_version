"""OpenRouter API client for making LLM requests."""

import httpx
from typing import List, Dict, Any, Optional, Tuple
from .config import OPENROUTER_API_KEY, OPENROUTER_API_URL, API_ENDPOINTS


def get_provider_config(model: str) -> Tuple[Optional[str], Optional[str], Optional[Dict]]:
    """
    Determine the provider and configuration for a given model.
    Returns: (provider_name, mapped_model_name, config_dict)
    """
    if "/" in model:
        provider, model_name = model.split("/", 1)
        if provider in API_ENDPOINTS:
            config = API_ENDPOINTS[provider]
            # Check if model needs mapping
            if "model_mapping" in config and model_name in config["model_mapping"]:
                mapped_name = config["model_mapping"][model_name]
                return provider, mapped_name, config
            return provider, model_name, config
    
    return None, None, None


async def query_model(
    model: str,
    messages: List[Dict[str, str]],
    timeout: float = 120.0
) -> Optional[Dict[str, Any]]:
    """
    Query a single model via OpenRouter API or direct provider API.

    Args:
        model: Model identifier (e.g., "google/gemini-2.5-pro" or "openai/gpt-4o")
        messages: List of message dicts with 'role' and 'content'
        timeout: Request timeout in seconds

    Returns:
        Response dict with 'content' and optional 'reasoning_details', or None if failed
    """
    provider, mapped_model, config = get_provider_config(model)
    
    if config:
        # Use specific provider configuration
        api_key = config["api_key"]
        if not api_key:
            print(f"Error: API key for {provider} is missing.")
            return None
            
        # Construct URL
        url = config["base_url"]
        if "{model}" in url:
            url = url.format(model=mapped_model)
            
        # Construct Headers
        headers = {
            "Content-Type": "application/json",
        }
        
        auth_header = config.get("auth_header", "Authorization")
        auth_format = config.get("auth_format", "Bearer {api_key}")
        headers[auth_header] = auth_format.format(api_key=api_key)
        
        # Construct Payload
        if provider == "google":
            # Google Gemini format
            contents = []
            for msg in messages:
                role = "user" if msg["role"] == "user" else "model"
                contents.append({
                    "role": role,
                    "parts": [{"text": msg["content"]}]
                })
            payload = {
                "contents": contents,
                "generationConfig": {
                    "temperature": 0.7,
                }
            }
        else:
            # Standard OpenAI format
            payload = {
                "model": mapped_model,
                "messages": messages,
            }
            
    else:
        # Fallback to OpenRouter
        url = OPENROUTER_API_URL
        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/andrejkarpathy/llm-council",
        }
        payload = {
            "model": model,
            "messages": messages,
        }

    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(
                url,
                headers=headers,
                json=payload
            )
            
            if response.status_code != 200:
                print(f"Error querying {model}: Status {response.status_code}, Body: {response.text}")
                return None
                
            response.raise_for_status()
            data = response.json()
            
            # Parse Response
            if config and provider == "google":
                # Google Gemini response parsing
                if "candidates" in data and len(data["candidates"]) > 0:
                    candidate = data["candidates"][0]
                    content = candidate.get("content", {}).get("parts", [{}])[0].get("text", "")
                    return {
                        'content': content,
                        'reasoning_details': None
                    }
                else:
                    return None
            else:
                # Standard OpenAI response parsing
                if 'choices' in data and len(data['choices']) > 0:
                    message = data['choices'][0]['message']
                    return {
                        'content': message.get('content'),
                        'reasoning_details': message.get('reasoning_details')
                    }
                else:
                    return None

    except Exception as e:
        print(f"Error querying model {model}: {e}")
        return None


async def query_models_parallel(
    models: List[str],
    messages: List[Dict[str, str]]
) -> Dict[str, Optional[Dict[str, Any]]]:
    """
    Query multiple models in parallel.

    Args:
        models: List of model identifiers
        messages: List of message dicts to send to each model

    Returns:
        Dict mapping model identifier to response dict (or None if failed)
    """
    import asyncio

    # Create tasks for all models
    tasks = [query_model(model, messages) for model in models]

    # Wait for all to complete
    responses = await asyncio.gather(*tasks)

    # Map models to their responses
    return {model: response for model, response in zip(models, responses)}
