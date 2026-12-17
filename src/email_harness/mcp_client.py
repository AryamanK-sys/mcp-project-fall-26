"""Week 3: connect the agent to MCP tools (TODO 8 and optional TODO 9)."""

from .helpers import async_helpers


def list_tools(server_url):
    """Return the MCP server's tools as dictionaries."""
    result = async_helpers.run_async(
        async_helpers.async_list_tools(server_url)
    )
    tools = []

    # Keep only the fields needed to describe each tool to Gemini.
    for tool in result.tools:
        tools.append(
            {
                "name": tool.name,
                "description": tool.description or "",
                "input_schema": tool.input_schema or {
                    "type": "object",
                    "properties": {},
                },
            }
        )

    return tools


def call_tool(server_url, tool_name, arguments):
    """Call one MCP tool and return its structured result or an error."""
    # TODO 8: call the named MCP tool and return its result.
    # Hint 1: use async_helpers.run_async with async_helpers.async_call_tool,
    #         passing server_url, tool_name and arguments.
    # Hint 2: check result.is_error. The result content can have multiple
    #         blocks, so implement a way to join their text for the error.
    # Hint 3: prefer result.structured_content when it exists; otherwise join
    #         text content and return it as {"result": ...}. Return failures as
    #         {"error": ...}.
    result = async_helpers.run_async(
        async_helpers.async_call_tool(server_url, tool_name, arguments)
    )

    text_parts = []
    for block in result.content:
        text = getattr(block, "text", None)
        if text:
            text_parts.append(text)

    combined_text = "\n".join(text_parts)

    if result.is_error:
        return {
            "error": combined_text or f"Tool '{tool_name}' failed."
        }

    if result.structured_content is not None:
        return result.structured_content

    return {"result": combined_text}


def read_resource(server_url, resource_uri):
    """Read a text resource from an MCP server."""
    # OPTIONAL TODO 9: read a text resource from the MCP server.
    # Hint 1: use async_helpers.run_async with async_helpers.async_read_resource.
    # Hint 2: result.contents can contain multiple blocks. Join their text;
    #         implement this text-extraction logic yourself.
    # Hint 3: raise ValueError if the resource has no text to return.
    result = async_helpers.run_async(
        async_helpers.async_read_resource(server_url, resource_uri)
    )

    text_parts = []
    for block in result.contents:
        text = getattr(block, "text", None)
        if text:
            text_parts.append(text)

    if not text_parts:
        raise ValueError("Resource did not return text.")

    return "\n".join(text_parts)


def get_prompt(server_url, prompt_name, arguments=None):
    """Get a prompt from an MCP server and join its text messages."""
    # OPTIONAL TODO 9: get a prompt from the MCP server.
    # Hint 1: use async_helpers.run_async with async_helpers.async_get_prompt;
    #         pass {} when arguments is None.
    # Hint 2: collect the text from each message in result.messages and join
    #         the parts with a blank line.
    # Hint 3: raise ValueError if the prompt has no text messages.
    if arguments is None:
        arguments = {}

    result = async_helpers.run_async(
        async_helpers.async_get_prompt(
            server_url, prompt_name, arguments
        )
    )

    text_parts = []
    for message in result.messages:
        text = getattr(message.content, "text", None)
        if text:
            text_parts.append(text)

    if not text_parts:
        raise ValueError("Prompt did not return text.")

    return "\n\n".join(text_parts)
