import tiktoken

openai_encoding = tiktoken.get_encoding("cl100k_base")

def count_text_tokens(text: str):
    """Count the number of tokens in a given text using OpenAI's cl100k_base encoding."""
    return len(openai_encoding.encode(text))